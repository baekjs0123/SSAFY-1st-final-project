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
      <div v-for="board in boards" :key="board.id" @click="viewBoard(board.id)" class="board-item">
        <div class="board-main">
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
        <template v-for="item in paginationItems" :key="item.key">
          <button 
            v-if="item.type === 'page'"
            @click="goToPage(item.page)"
            :class="['page-btn', { active: item.page === pagination.current_page }]"
          >
            {{ item.page }}
          </button>
          <span v-else-if="item.type === 'ellipsis'" class="ellipsis">...</span>
        </template>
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
const searchQuery = ref('')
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
    
    const params = { page }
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

// 페이지네이션 아이템 계산
const paginationItems = computed(() => {
  const items = []
  const current = pagination.value.current_page
  const total = pagination.value.total_pages
  
  if (total <= 7) {
    // 총 페이지가 7개 이하면 모든 페이지 표시
    for (let i = 1; i <= total; i++) {
      items.push({ type: 'page', page: i, key: `page-${i}` })
    }
  } else {
    // 복잡한 페이지네이션 로직
    if (current <= 3) {
      // 현재 페이지가 앞쪽에 있을 때: 1 2 3 4 ... 마지막
      for (let i = 1; i <= 4; i++) {
        items.push({ type: 'page', page: i, key: `page-${i}` })
      }
      items.push({ type: 'ellipsis', key: 'ellipsis-1' })
      items.push({ type: 'page', page: total, key: `page-${total}` })
    } else if (current >= total - 2) {
      // 현재 페이지가 뒤쪽에 있을 때: 1 ... 마지막-3 마지막-2 마지막-1 마지막
      items.push({ type: 'page', page: 1, key: 'page-1' })
      items.push({ type: 'ellipsis', key: 'ellipsis-1' })
      for (let i = total - 3; i <= total; i++) {
        items.push({ type: 'page', page: i, key: `page-${i}` })
      }
    } else {
      // 현재 페이지가 중간에 있을 때: 1 ... 현재-1 현재 현재+1 ... 마지막
      items.push({ type: 'page', page: 1, key: 'page-1' })
      items.push({ type: 'ellipsis', key: 'ellipsis-1' })
      for (let i = current - 1; i <= current + 1; i++) {
        items.push({ type: 'page', page: i, key: `page-${i}` })
      }
      items.push({ type: 'ellipsis', key: 'ellipsis-2' })
      items.push({ type: 'page', page: total, key: `page-${total}` })
    }
  }
  
  return items
})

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

.category-select {
  padding: 10px 15px;
  border: 2px solid #e0e6ed;
  border-radius: 8px;
  font-size: 14px;
  background: white;
  cursor: pointer;
  min-width: 150px;
}

.category-select:focus {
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

.write-btn {
  padding: 12px 24px;
  background: #27ae60;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
  transition: background 0.3s;
}

.write-btn:hover {
  background: #229954;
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
  gap: 15px;
}

.board-item {
  background: white;
  border: 1px solid #e0e6ed;
  border-radius: 12px;
  padding: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.board-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
  border-color: #3498db;
}

.board-main {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.board-info {
  flex: 1;
}

.category-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
  margin-bottom: 8px;
}

.category-general { background: #ecf0f1; color: #2c3e50; }
.category-review { background: #e8f5e8; color: #27ae60; }
.category-tips { background: #fff3cd; color: #856404; }
.category-question { background: #e1ecf4; color: #0366d6; }

.board-title-text {
  font-size: 1.3em;
  color: #2c3e50;
  margin-bottom: 10px;
  font-weight: 600;
  line-height: 1.4;
}

.board-meta {
  display: flex;
  gap: 15px;
  color: #7f8c8d;
  font-size: 14px;
  align-items: center;
}

.author {
  font-weight: 600;
  color: #2c3e50;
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
  color: #2c3e50;
  margin-bottom: 10px;
}

.error-message {
  text-align: center;
  padding: 40px;
  color: #e74c3c;
}

.retry-btn {
  margin-top: 15px;
  padding: 10px 20px;
  background: #e74c3c;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
}

.retry-btn:hover {
  background: #c0392b;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 10px;
  margin: 30px 0;
  padding: 20px;
}

.pagination-btn {
  padding: 10px 16px;
  background: #3498db;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.3s ease;
}

.pagination-btn:hover:not(:disabled) {
  background: #2980b9;
  transform: translateY(-1px);
}

.pagination-btn:disabled {
  background: #bdc3c7;
  cursor: not-allowed;
  transform: none;
}

.page-numbers {
  display: flex;
  gap: 5px;
  align-items: center;
}

.page-btn {
  padding: 8px 12px;
  background: white;
  color: #3498db;
  border: 2px solid #3498db;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 500;
  min-width: 40px;
  transition: all 0.3s ease;
}

.page-btn:hover {
  background: #3498db;
  color: white;
  transform: translateY(-1px);
}

.page-btn.active {
  background: #3498db;
  color: white;
  box-shadow: 0 2px 8px rgba(52, 152, 219, 0.3);
}

.ellipsis {
  padding: 8px 12px;
  color: #7f8c8d;
  font-weight: 500;
  display: flex;
  align-items: center;
  justify-content: center;
  min-width: 40px;
}

.page-info {
  text-align: center;
  color: #7f8c8d;
  font-size: 14px;
  margin-bottom: 20px;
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
  
  .board-meta {
    flex-wrap: wrap;
    gap: 10px;
  }
  
  .pagination {
    flex-wrap: wrap;
    gap: 8px;
  }
  
  .page-numbers {
    gap: 3px;
  }
  
  .page-btn {
    padding: 6px 10px;
    min-width: 35px;
    font-size: 14px;
  }
}
</style> 