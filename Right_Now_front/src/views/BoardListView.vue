<template>
  <div class="board-list-container">
    <!-- 헤더 -->
    <div class="board-header">
      <h1 class="board-title">💬 커뮤니티 게시판</h1>
      <p class="board-subtitle">회원들과 자유롭게 소통해보세요</p>
    </div>

    <!-- 필터 및 검색 -->
    <div class="board-controls">
      <div class="filter-section">
        <!-- 카테고리 필터 -->
        <select v-model="selectedCategory" @change="handleSearch" class="category-select">
          <option value="">전체 카테고리</option>
          <option v-for="category in categories" :key="category.value" :value="category.value">
            {{ category.label }}
          </option>
        </select>

        <!-- 정렬 옵션 -->
        <select v-model="selectedOrdering" @change="handleSearch" class="ordering-select">
          <option value="popular">인기순 (좋아요)</option>
          <option value="latest">최신순</option>
          <option value="oldest">오래된순</option>
          <option value="views">조회수순</option>
        </select>

        <!-- 검색 -->
        <div class="search-box">
          <input 
            v-model="searchQuery" 
            @keyup.enter="handleSearch"
            placeholder="제목, 내용, 작성자 검색..." 
            class="search-input"
          >
          <button @click="handleSearch" class="search-btn">🔍</button>
        </div>
      </div>

      <div class="action-section">
        <button v-if="authStore.isAuthenticated" @click="$router.push('/board/create')" class="write-btn">
          ✏️ 글쓰기
        </button>
      </div>
    </div>

    <!-- 로딩 -->
    <div v-if="loading" class="loading">
      <div class="spinner"></div>
      <p>게시글을 불러오는 중...</p>
    </div>

    <!-- 게시글 목록 -->
    <div v-else-if="boards.length > 0" class="board-list">
      <div v-for="board in boards" :key="board.id" class="board-item">
        <div class="board-main" @click="viewBoard(board.id)">
          <div class="board-info">
            <span class="category-badge" :class="`category-${board.category}`">
              {{ board.category_display }}
            </span>
            <h3 class="board-title-text">{{ board.title }}</h3>
            <div class="board-meta">
              <span class="author">{{ board.author.display_name }}</span>
              <span class="date">{{ formatDate(board.created_at) }}</span>
              <span class="views">👁️ {{ board.views }}</span>
              <span class="comments">💬 {{ board.comments_count }}</span>
            </div>
          </div>
        </div>
        
        <!-- 좋아요/싫어요 섹션 -->
        <div class="board-actions" @click.stop>
          <div class="like-section">
            <button 
              v-if="authStore.isAuthenticated"
              @click="handleLike(board, 'like')"
              :class="['like-btn', { active: board.user_like_status === 'like' }]"
              :disabled="likeLoading"
            >
              <span class="emoji">👍</span>
              <span class="count">{{ board.likes_count || 0 }}</span>
            </button>
            <button 
              v-if="authStore.isAuthenticated"
              @click="handleLike(board, 'dislike')"
              :class="['dislike-btn', { active: board.user_like_status === 'dislike' }]"
              :disabled="likeLoading"
            >
              <span class="emoji">👎</span>
              <span class="count">{{ board.dislikes_count || 0 }}</span>
            </button>
            
            <!-- 비로그인 사용자용 표시 -->
            <div v-else class="like-display">
              <span class="like-info">👍 {{ board.likes_count || 0 }}</span>
              <span class="dislike-info">👎 {{ board.dislikes_count || 0 }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 빈 상태 -->
    <div v-else class="empty-state">
      <div class="empty-icon">📝</div>
      <h3 v-if="searchQuery || selectedCategory">검색 결과가 없습니다</h3>
      <h3 v-else>게시글이 없습니다</h3>
      <p v-if="searchQuery || selectedCategory">
        다른 검색 조건을 시도해보세요.
      </p>
    </div>

    <!-- 페이지네이션 -->
    <div v-if="pagination.total_pages > 1" class="pagination">
      <button 
        @click="goToPage(pagination.current_page - 1)" 
        :disabled="!pagination.previous"
        class="pagination-btn"
      >
        ← 이전
      </button>
      
      <div class="page-numbers">
        <button 
          v-for="page in Array.from({length: pagination.total_pages}, (_, i) => i + 1)"
          :key="page"
          @click="goToPage(page)"
          :class="['page-btn', { active: page === pagination.current_page }]"
          v-show="Math.abs(page - pagination.current_page) <= 2 || page === 1 || page === pagination.total_pages"
        >
          {{ page }}
        </button>
      </div>
      
      <button 
        @click="goToPage(pagination.current_page + 1)" 
        :disabled="!pagination.next"
        class="pagination-btn"
      >
        다음 →
      </button>
    </div>

    <!-- 페이지 정보 -->
    <div v-if="pagination.count > 0" class="page-info">
      총 {{ pagination.count }}개의 게시글 ({{ pagination.current_page }} / {{ pagination.total_pages }} 페이지)
    </div>

    <!-- 에러 메시지 -->
    <div v-if="error" class="error-message">
      <p>❌ {{ error }}</p>
      <button @click="handleSearch" class="retry-btn">다시 시도</button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'
import { boardApi } from '@/data/boardApi'

const router = useRouter()
const authStore = useAuthStore()

// 반응형 데이터
const boards = ref([])
const categories = ref([])
const loading = ref(false)
const error = ref('')
const selectedCategory = ref('')
const selectedOrdering = ref('popular')
const searchQuery = ref('')
const likeLoading = ref(false)
const pagination = ref({
  count: 0,
  next: null,
  previous: null,
  current_page: 1,
  total_pages: 1
})

// 게시글 목록 로드
const loadBoards = async (page = 1) => {
  try {
    loading.value = true
    error.value = ''
    
    const params = { page, ordering: selectedOrdering.value }
    if (selectedCategory.value) params.category = selectedCategory.value
    if (searchQuery.value.trim()) params.search = searchQuery.value.trim()
    
    const response = await boardApi.getBoards(params)
    
    // 페이지네이션 응답 처리
    if (response.data.results) {
      boards.value = response.data.results
      pagination.value = {
        count: response.data.count,
        next: response.data.next,
        previous: response.data.previous,
        current_page: page,
        total_pages: Math.ceil(response.data.count / 10)
      }
    } else {
      // 기존 방식 (페이지네이션 없는 경우)
      boards.value = response.data
    }
  } catch (err) {
    console.error('게시글 로드 실패:', err)
    error.value = '게시글을 불러오는 중 오류가 발생했습니다.'
  } finally {
    loading.value = false
  }
}

// 좋아요/싫어요 처리
const handleLike = async (board, likeType) => {
  if (likeLoading.value) return
  
  try {
    likeLoading.value = true
    
    const response = await boardApi.likeBoard(board.id, { like_type: likeType })
    
    // 게시글 데이터 업데이트
    board.likes_count = response.data.likes_count
    board.dislikes_count = response.data.dislikes_count
    board.user_like_status = response.data.user_like_status
    
  } catch (err) {
    console.error('좋아요/싫어요 처리 실패:', err)
    alert('좋아요/싫어요 처리 중 오류가 발생했습니다.')
  } finally {
    likeLoading.value = false
  }
}

// 페이지 변경
const goToPage = (page) => {
  if (page >= 1 && page <= pagination.value.total_pages) {
    loadBoards(page)
  }
}

// 검색 시 첫 페이지로 이동
const handleSearch = () => {
  pagination.value.current_page = 1
  loadBoards(1)
}

// 카테고리 목록 로드
const loadCategories = async () => {
  try {
    const response = await boardApi.getCategories()
    categories.value = response.data
  } catch (err) {
    console.error('카테고리 로드 실패:', err)
  }
}

// 게시글 상세 보기
const viewBoard = (boardId) => {
  router.push(`/board/${boardId}`)
}

// 날짜 포맷팅 (정확한 생성일시 표시)
const formatDate = (dateString) => {
  const date = new Date(dateString)
  
  // 한국 시간대로 변환
  const options = {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    timeZone: 'Asia/Seoul',
    hour12: false
  }
  
  return date.toLocaleString('ko-KR', options)
}

// 컴포넌트 마운트
onMounted(() => {
  console.log('BoardListView mounted')
  console.log('authStore.isAuthenticated:', authStore.isAuthenticated)
  console.log('authStore.user:', authStore.user)
  console.log('authStore.accessToken:', authStore.accessToken)
  loadCategories()
  loadBoards()
})
</script>

<style scoped>
.board-list-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.board-header {
  text-align: center;
  margin-bottom: 40px;
}

.board-title {
  font-size: 2.5em;
  color: #2c3e50;
  margin-bottom: 10px;
  font-weight: 700;
}

.board-subtitle {
  color: #7f8c8d;
  font-size: 1.1em;
}

.board-controls {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  gap: 20px;
  flex-wrap: wrap;
}

.filter-section {
  display: flex;
  gap: 15px;
  align-items: center;
  flex-wrap: wrap;
}

.category-select, .ordering-select {
  padding: 10px 15px;
  border: 2px solid #e0e6ed;
  border-radius: 8px;
  font-size: 14px;
  background: white;
  cursor: pointer;
  min-width: 150px;
}

.category-select:focus, .ordering-select:focus {
  outline: none;
  border-color: #3498db;
}

.search-box {
  display: flex;
  border: 2px solid #e0e6ed;
  border-radius: 8px;
  overflow: hidden;
  background: white;
}

.search-input {
  padding: 10px 15px;
  border: none;
  outline: none;
  flex: 1;
  min-width: 250px;
}

.search-btn {
  padding: 10px 15px;
  background: #3498db;
  color: white;
  border: none;
  cursor: pointer;
  transition: background 0.3s;
}

.search-btn:hover {
  background: #2980b9;
}

.action-section {
  display: flex;
  gap: 10px;
}

.write-btn {
  padding: 12px 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 25px;
  cursor: pointer;
  font-weight: 600;
  font-size: 14px;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
  transition: all 0.3s ease;
}

.write-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
}

.loading {
  text-align: center;
  padding: 60px 20px;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #3498db;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 20px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.board-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.board-item {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px;
}

.board-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
}

.board-main {
  flex: 1;
  cursor: pointer;
}

.board-info {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.category-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  width: fit-content;
}

.category-general {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.category-review {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: white;
}

.category-tips {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  color: white;
}

.category-question {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
  color: white;
}

.board-title-text {
  font-size: 1.3em;
  font-weight: 600;
  color: #2c3e50;
  margin: 0;
  line-height: 1.4;
}

.board-meta {
  display: flex;
  align-items: center;
  gap: 15px;
  font-size: 14px;
  color: #7f8c8d;
  flex-wrap: wrap;
}

.author {
  font-weight: 600;
  color: #3498db;
}

.date, .views, .comments {
  display: flex;
  align-items: center;
  gap: 4px;
}

.board-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-left: 20px;
}

.like-section {
  display: flex;
  gap: 8px;
  align-items: center;
}

.like-btn, .dislike-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 8px 12px;
  border: 2px solid transparent;
  border-radius: 20px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.3s ease;
  background: #f8f9fa;
  color: #6c757d;
  min-width: 60px;
  justify-content: center;
}

.like-btn:hover {
  background: #e3f2fd;
  border-color: #2196f3;
  color: #2196f3;
  transform: translateY(-1px);
}

.dislike-btn:hover {
  background: #ffebee;
  border-color: #f44336;
  color: #f44336;
  transform: translateY(-1px);
}

.like-btn.active {
  background: linear-gradient(135deg, #2196f3 0%, #21cbf3 100%);
  border-color: #2196f3;
  color: white;
  box-shadow: 0 4px 15px rgba(33, 150, 243, 0.3);
}

.dislike-btn.active {
  background: linear-gradient(135deg, #f44336 0%, #ff6b6b 100%);
  border-color: #f44336;
  color: white;
  box-shadow: 0 4px 15px rgba(244, 67, 54, 0.3);
}

.like-btn:disabled, .dislike-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}

.like-display {
  display: flex;
  gap: 12px;
  align-items: center;
  font-size: 14px;
  color: #6c757d;
}

.like-info, .dislike-info {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 6px 10px;
  background: #f8f9fa;
  border-radius: 15px;
}

.empty-state {
  text-align: center;
  padding: 80px 20px;
  color: #7f8c8d;
}

.empty-icon {
  font-size: 4em;
  margin-bottom: 20px;
}

.empty-state h3 {
  font-size: 1.5em;
  margin-bottom: 10px;
  color: #2c3e50;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 10px;
  margin: 40px 0 20px 0;
}

.pagination-btn {
  padding: 10px 20px;
  border: 2px solid #e0e6ed;
  background: white;
  color: #2c3e50;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.3s ease;
}

.pagination-btn:hover:not(:disabled) {
  background: #3498db;
  color: white;
  border-color: #3498db;
}

.pagination-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.page-numbers {
  display: flex;
  gap: 5px;
}

.page-btn {
  width: 40px;
  height: 40px;
  border: 2px solid #e0e6ed;
  background: white;
  color: #2c3e50;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.3s ease;
}

.page-btn:hover {
  background: #3498db;
  color: white;
  border-color: #3498db;
}

.page-btn.active {
  background: #3498db;
  color: white;
  border-color: #3498db;
}

.page-info {
  text-align: center;
  color: #7f8c8d;
  font-size: 14px;
  margin-bottom: 20px;
}

.error-message {
  text-align: center;
  padding: 40px 20px;
  color: #e74c3c;
}

.retry-btn {
  margin-top: 15px;
  padding: 10px 20px;
  background: #e74c3c;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 500;
}

.retry-btn:hover {
  background: #c0392b;
}

@media (max-width: 768px) {
  .board-controls {
    flex-direction: column;
    align-items: stretch;
  }
  
  .filter-section {
    justify-content: center;
  }
  
  .search-input {
    min-width: 200px;
  }
  
  .board-item {
    flex-direction: column;
    align-items: stretch;
    gap: 15px;
  }
  
  .board-actions {
    margin-left: 0;
    justify-content: center;
  }
  
  .board-meta {
    justify-content: center;
  }
  
  .pagination {
    flex-wrap: wrap;
  }
}
</style> 