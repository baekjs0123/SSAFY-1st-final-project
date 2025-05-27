<template>
  <div class="board-detail-container">
    <!-- 로딩 -->
    <div v-if="loading" class="loading">
      <div class="spinner"></div>
      <p>게시글을 불러오는 중...</p>
    </div>

    <!-- 게시글 내용 -->
    <div v-else-if="board" class="board-content">
      <!-- 상단 네비게이션 -->
      <div class="nav-section">
        <button @click="$router.push('/board')" class="back-btn">
          ← 목록으로
        </button>
        <div v-if="board.can_edit || board.can_delete" class="action-buttons">
          <button v-if="board.can_edit" @click="editBoard" class="edit-btn">
            ✏️ 수정
          </button>
          <button v-if="board.can_delete" @click="deleteBoard" class="delete-btn">
            ✅ 삭제
          </button>
        </div>
      </div>

      <!-- 게시글 헤더 -->
      <div class="board-header">
        <span class="category-badge" :class="`category-${board.category}`">
          {{ board.category_display }}
        </span>
        <h1 class="board-title">{{ board.title }}</h1>
        <div class="board-meta">
          <div class="author-info">
            <span class="author">{{ board.author.display_name }}</span>
            <span class="date">{{ formatDate(board.created_at) }}</span>
          </div>
          <div class="stats">
            <span class="views">👁️ {{ board.views }}</span>
            <span class="comments-count">💬 {{ totalCommentsCount }}</span>
          </div>
        </div>
      </div>

      <!-- 게시글 본문 -->
      <div class="board-body">
        <div class="content" v-html="formatContent(board.content)"></div>
      </div>

      <!-- 좋아요/싫어요 섹션 -->
      <div class="board-like-section">
        <div v-if="authStore.isAuthenticated" class="like-buttons">
          <button 
            @click="handleLike('like')"
            :class="['like-btn', { active: board.user_like_status === 'like' }]"
            :disabled="likeLoading"
            :title="board.user_like_status === 'like' ? '좋아요 취소' : '좋아요'"
          >
            <span class="emoji">👍</span>
            <span class="text">좋아요</span>
            <span class="count">({{ board.likes_count || 0 }})</span>
          </button>
          <button 
            @click="handleLike('dislike')"
            :class="['dislike-btn', { active: board.user_like_status === 'dislike' }]"
            :disabled="likeLoading"
            :title="board.user_like_status === 'dislike' ? '싫어요 취소' : '싫어요'"
          >
            <span class="emoji">👎</span>
            <span class="text">싫어요</span>
            <span class="count">({{ board.dislikes_count || 0 }})</span>
          </button>
        </div>
        <div v-else class="like-display">
          <span class="like-info">👍 좋아요 {{ board.likes_count || 0 }}개</span>
          <span class="dislike-info">👎 싫어요 {{ board.dislikes_count || 0 }}개</span>
        </div>
      </div>

      <!-- 댓글 섹션 -->
      <div class="comments-section">
        <div class="comments-header">
          <h3>💬 댓글 {{ totalCommentsCount }}개</h3>
        </div>

        <!-- 댓글 작성 폼 -->
        <div v-if="authStore.isAuthenticated" class="comment-form">
          <div class="form-header">
            <span class="current-user">{{ authStore.displayName }}</span>
          </div>
          <textarea 
            v-model="newComment" 
            placeholder="댓글을 입력하세요..."
            rows="3"
            class="comment-input"
          ></textarea>
          <div class="form-actions">
            <button @click="submitComment" :disabled="!newComment.trim()" class="submit-btn">
              댓글 작성
            </button>
          </div>
        </div>

        <div v-else class="login-prompt">
          <p>댓글을 작성하려면 <router-link to="/login">로그인</router-link>이 필요합니다.</p>
        </div>

        <!-- 댓글 목록 -->
        <div class="comments-list">
          <CommentItem 
            v-for="comment in board.comments" 
            :key="comment.id"
            :comment="comment"
            @reply="handleReply"
            @edit="handleEditComment"
            @delete="handleDeleteComment"
            @like-updated="handleCommentLikeUpdated"
          />
        </div>
      </div>
    </div>

    <!-- 에러 메시지 -->
    <div v-else-if="error" class="error-message">
      <h2>❌ 오류가 발생했습니다</h2>
      <p>{{ error }}</p>
      <button @click="loadBoard" class="retry-btn">다시 시도</button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'
import { boardApi, commentApi } from '@/data/boardApi'
import CommentItem from '@/components/CommentItem.vue'
import { showSuccess, showError } from '@/utils/notifications'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

// 반응형 데이터
const board = ref(null)
const loading = ref(false)
const error = ref('')
const newComment = ref('')
const likeLoading = ref(false)

// 전체 댓글 수 계산 (답글 포함)
const totalCommentsCount = computed(() => {
  if (!board.value) return 0
  
  // 백엔드에서 제공하는 comments_count가 있으면 우선 사용
  if (board.value.comments_count !== undefined) {
    return board.value.comments_count
  }
  
  // 없으면 클라이언트에서 계산
  if (!board.value.comments) return 0
  
  let count = 0
  board.value.comments.forEach(comment => {
    count++ // 최상위 댓글
    if (comment.replies) {
      count += comment.replies.length // 답글들
    }
  })
  return count
})

// 게시글 로드
const loadBoard = async () => {
  try {
    loading.value = true
    error.value = ''
    
    const response = await boardApi.getBoard(route.params.id)
    board.value = response.data
    
    
  } catch (err) {
    console.error('게시글 로드 실패:', err)
    if (err.response?.status === 404) {
      error.value = '게시글을 찾을 수 없습니다.'
    } else {
      error.value = '게시글을 불러오는 중 오류가 발생했습니다.'
    }
  } finally {
    loading.value = false
  }
}

// 게시글 수정
const editBoard = () => {
  router.push(`/board/edit/${board.value.id}`)
}

// 게시글 삭제
const deleteBoard = async () => {
  try {
    await boardApi.deleteBoard(board.value.id)
    showSuccess('게시글이 삭제되었습니다.')
    router.push('/board')
  } catch (err) {
    console.error('게시글 삭제 실패:', err)
    showError('게시글 삭제 중 오류가 발생했습니다.')
  }
}

// 댓글 작성
const submitComment = async () => {
  if (!newComment.value.trim()) {
    return
  }
  
  try {
    const commentData = {
      content: newComment.value.trim(),
      board: board.value.id
    }
    
    const response = await commentApi.createComment(commentData)
    newComment.value = ''
    await loadBoard() // 게시글 다시 로드하여 댓글 갱신
  } catch (err) {
    console.error('댓글 작성 실패:', err)
    showError(`댓글 작성 중 오류가 발생했습니다: ${err.response?.data?.detail || err.message}`)
  }
}

// 답글 작성
const handleReply = async (commentId, content) => {
  try {
    await commentApi.createReply(commentId, { content })
    await loadBoard() // 게시글 다시 로드하여 댓글 갱신
  } catch (err) {
    console.error('답글 작성 실패:', err)
    showError('답글 작성 중 오류가 발생했습니다.')
  }
}

// 댓글 수정
const handleEditComment = async (editData) => {
  try {
    // editData가 객체인 경우 (새로운 형태)
    if (editData && typeof editData === 'object' && editData.commentId) {
      await commentApi.updateComment(editData.commentId, { content: editData.content })
    } 
    // 이전 형태와의 호환성을 위해 (commentId, content) 형태도 지원
    else if (arguments.length === 2) {
      const [commentId, content] = arguments
      await commentApi.updateComment(commentId, { content })
    }
    
    await loadBoard() // 게시글 다시 로드하여 댓글 갱신
  } catch (err) {
    console.error('댓글 수정 실패:', err)
    showError('댓글 수정 중 오류가 발생했습니다.')
  }
}

// 댓글 삭제
const handleDeleteComment = async (commentId) => {
  try {
    await commentApi.deleteComment(commentId)
    await loadBoard() // 게시글 다시 로드하여 댓글 갱신
  } catch (err) {
    console.error('댓글 삭제 실패:', err)
    showError('댓글 삭제 중 오류가 발생했습니다.')
  }
}

// 좋아요/싫어요 처리
const handleLike = async (likeType) => {
  if (likeLoading.value) return
  
  try {
    likeLoading.value = true
    
    const response = await boardApi.likeBoard(board.value.id, { like_type: likeType })
    
    // 게시글 데이터 업데이트
    board.value.likes_count = response.data.likes_count
    board.value.dislikes_count = response.data.dislikes_count
    board.value.user_like_status = response.data.user_like_status
    
  } catch (err) {
    console.error('좋아요/싫어요 처리 실패:', err)
    showError('좋아요/싫어요 처리 중 오류가 발생했습니다.')
  } finally {
    likeLoading.value = false
  }
}

// 댓글 좋아요/싫어요 업데이트 처리
const handleCommentLikeUpdated = (data) => {
  // 댓글 좋아요/싫어요 상태가 업데이트되었을 때 필요한 처리
  console.log('댓글 좋아요/싫어요 업데이트:', data)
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

// 내용 포맷팅 (줄바꿈 처리)
const formatContent = (content) => {
  return content.replace(/\n/g, '<br>')
}

// 컴포넌트 마운트
onMounted(() => {
  loadBoard()
})
</script>

<style scoped>
.board-detail-container {
  max-width: 1000px;
  margin: 0 auto;
  padding: 20px;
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

.nav-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 20px 0 40px 0; /* 상하 여백 늘림 */
  padding: 0 10px; /* 좌우 여백 추가 */
}

.back-btn {
  padding: 12px 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 25px; /* 더 둥글게 */
  cursor: pointer;
  font-weight: 600;
  font-size: 14px;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  gap: 5px;
}

.back-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
}

.action-buttons {
  display: flex;
  gap: 15px; /* 버튼 간격 늘림 */
}

.edit-btn, .delete-btn {
  padding: 12px 20px;
  border: none;
  border-radius: 25px; /* 더 둥글게 */
  cursor: pointer;
  font-weight: 600;
  font-size: 14px;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  gap: 6px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
}

.edit-btn {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  color: white;
}

.edit-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(79, 172, 254, 0.4);
}

.delete-btn {
  background: linear-gradient(135deg, #ff6b6b 0%, #ee5a52 100%);
  color: white;
  position: relative;
  overflow: hidden;
}

.delete-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(255, 107, 107, 0.4);
}

.delete-btn::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
  transition: left 0.5s ease;
}

.delete-btn:hover::before {
  left: 100%;
}

.board-content {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  overflow: hidden;
}

.board-header {
  padding: 30px;
  border-bottom: 1px solid #e9ecef;
}

.category-badge {
  display: inline-block;
  padding: 6px 16px;
  border-radius: 20px;
  font-size: 14px;
  font-weight: 600;
  margin-bottom: 15px;
}

.category-general { background: #ecf0f1; color: #2c3e50; }
.category-review { background: #e8f5e8; color: #27ae60; }
.category-tips { background: #fff3cd; color: #856404; }
.category-question { background: #e1ecf4; color: #0366d6; }

.board-title {
  font-size: 2em;
  color: #2c3e50;
  margin-bottom: 20px;
  line-height: 1.3;
  font-weight: 700;
}

.board-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  color: #7f8c8d;
  font-size: 14px;
}

.author-info {
  display: flex;
  gap: 15px;
  align-items: center;
}

.author {
  font-weight: 600;
  color: #2c3e50;
  font-size: 16px;
}

.stats {
  display: flex;
  gap: 15px;
  align-items: center;
}

.board-body {
  padding: 30px;
}

.content {
  font-size: 16px;
  line-height: 1.8;
  color: #2c3e50;
  word-break: break-word;
}

.board-like-section {
  background: white;
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 30px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
  text-align: center;
}

.like-buttons {
  display: flex;
  justify-content: center;
  gap: 20px;
  align-items: center;
}

.like-btn, .dislike-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 24px;
  border: 2px solid transparent;
  border-radius: 25px;
  cursor: pointer;
  font-size: 16px;
  font-weight: 600;
  transition: all 0.3s ease;
  background: #f8f9fa;
  color: #6c757d;
  min-width: 120px;
  justify-content: center;
}

.like-btn:hover {
  background: #e3f2fd;
  border-color: #2196f3;
  color: #2196f3;
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(33, 150, 243, 0.2);
}

.dislike-btn:hover {
  background: #ffebee;
  border-color: #f44336;
  color: #f44336;
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(244, 67, 54, 0.2);
}

.like-btn.active {
  background: linear-gradient(135deg, #2196f3 0%, #21cbf3 100%);
  border-color: #2196f3;
  color: white;
  box-shadow: 0 6px 20px rgba(33, 150, 243, 0.4);
  transform: translateY(-2px);
}

.dislike-btn.active {
  background: linear-gradient(135deg, #f44336 0%, #ff6b6b 100%);
  border-color: #f44336;
  color: white;
  box-shadow: 0 6px 20px rgba(244, 67, 54, 0.4);
  transform: translateY(-2px);
}

.like-btn:disabled, .dislike-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

.like-btn .emoji, .dislike-btn .emoji {
  font-size: 20px;
}

.like-display {
  display: flex;
  justify-content: center;
  gap: 30px;
  align-items: center;
  font-size: 16px;
  color: #6c757d;
}

.like-info, .dislike-info {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  background: #f8f9fa;
  border-radius: 20px;
  font-weight: 500;
}

.comments-section {
  border-top: 1px solid #e9ecef;
  padding: 30px;
}

.comments-header {
  margin-bottom: 25px;
}

.comments-header h3 {
  color: #2c3e50;
  font-size: 1.3em;
  font-weight: 600;
}

.comment-form {
  background: #f8f9fa;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 30px;
}

.form-header {
  margin-bottom: 15px;
}

.current-user {
  font-weight: 600;
  color: #2c3e50;
}

.comment-input {
  width: 100%;
  border: 2px solid #e9ecef;
  border-radius: 6px;
  padding: 15px;
  font-size: 14px;
  resize: vertical;
  font-family: inherit;
}

.comment-input:focus {
  outline: none;
  border-color: #3498db;
}

.form-actions {
  margin-top: 15px;
  text-align: right;
}

.submit-btn {
  padding: 10px 20px;
  background: #3498db;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 500;
  transition: background 0.3s;
}

.submit-btn:hover:not(:disabled) {
  background: #2980b9;
}

.submit-btn:disabled {
  background: #bdc3c7;
  cursor: not-allowed;
}

.login-prompt {
  text-align: center;
  padding: 30px;
  color: #7f8c8d;
  background: #f8f9fa;
  border-radius: 8px;
  margin-bottom: 30px;
}

.login-prompt a {
  color: #3498db;
  text-decoration: none;
  font-weight: 600;
}

.login-prompt a:hover {
  text-decoration: underline;
}

.comments-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.error-message {
  text-align: center;
  padding: 60px 20px;
  color: #e74c3c;
}

.retry-btn {
  margin-top: 20px;
  padding: 12px 24px;
  background: #e74c3c;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 500;
}

.retry-btn:hover {
  background: #c0392b;
}

@media (max-width: 768px) {
  .nav-section {
    flex-direction: column;
    gap: 15px;
    align-items: stretch;
  }
  
  .board-meta {
    flex-direction: column;
    gap: 10px;
    align-items: flex-start;
  }
  
  .board-header,
  .board-body,
  .comments-section {
    padding: 20px;
  }
  
  .board-title {
    font-size: 1.5em;
  }
}
</style> 