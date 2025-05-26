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
        <!-- 글래스모피즘 목록으로 버튼 (그레이 테마) -->
        <div class="button-wrap back-theme">
          <button @click="$router.push('/board')">
            <span>← 목록으로</span>
          </button>
          <div class="button-shadow"></div>
        </div>
        <div v-if="board.can_edit || board.can_delete" class="action-buttons">
          <!-- 글래스모피즘 수정 버튼 (블루 테마) -->
          <div v-if="board.can_edit" class="button-wrap edit-theme">
            <button @click="editBoard">
              <span>✏️ 수정</span>
            </button>
            <div class="button-shadow"></div>
          </div>
          <!-- 글래스모피즘 삭제 버튼 (레드 테마) -->
          <div v-if="board.can_delete" class="button-wrap delete-theme">
            <button @click="deleteBoard">
              <span>✅ 삭제</span>
            </button>
            <div class="button-shadow"></div>
          </div>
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

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

// 반응형 데이터
const board = ref(null)
const loading = ref(false)
const error = ref('')
const newComment = ref('')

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
  if (!confirm('정말로 이 게시글을 삭제하시겠습니까?')) return
  
  try {
    await boardApi.deleteBoard(board.value.id)
    alert('게시글이 삭제되었습니다.')
    router.push('/board')
  } catch (err) {
    console.error('게시글 삭제 실패:', err)
    alert('게시글 삭제 중 오류가 발생했습니다.')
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
    alert(`댓글 작성 중 오류가 발생했습니다: ${err.response?.data?.detail || err.message}`)
  }
}

// 답글 작성
const handleReply = async (commentId, content) => {
  try {
    await commentApi.createReply(commentId, { content })
    await loadBoard() // 게시글 다시 로드하여 댓글 갱신
  } catch (err) {
    console.error('답글 작성 실패:', err)
    alert('답글 작성 중 오류가 발생했습니다.')
  }
}

// 댓글 수정
const handleEditComment = async (commentId, content) => {
  try {
    await commentApi.updateComment(commentId, { content })
    await loadBoard() // 게시글 다시 로드하여 댓글 갱신
  } catch (err) {
    console.error('댓글 수정 실패:', err)
    alert('댓글 수정 중 오류가 발생했습니다.')
  }
}

// 댓글 삭제
const handleDeleteComment = async (commentId) => {
  if (!confirm('정말로 이 댓글을 삭제하시겠습니까?')) return
  
  try {
    await commentApi.deleteComment(commentId)
    await loadBoard() // 게시글 다시 로드하여 댓글 갱신
  } catch (err) {
    console.error('댓글 삭제 실패:', err)
    alert('댓글 삭제 중 오류가 발생했습니다.')
  }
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

/* ========== 글래스모피즘 버튼 스타일 (게시글 상세 페이지) ========== */

/* CSS 커스텀 속성 정의 */
@property --angle-1 {
  syntax: "<angle>";
  inherits: false;
  initial-value: -75deg;
}

@property --angle-2 {
  syntax: "<angle>";
  inherits: false;
  initial-value: -45deg;
}

/* 글래스모피즘 버튼 컨테이너 */
.button-wrap {
  position: relative;
  z-index: 2;
  border-radius: 999vw;
  background: transparent;
  pointer-events: none;
  transition: all 400ms cubic-bezier(0.25, 1, 0.5, 1);
  min-width: 80px;
  flex-shrink: 0;
}

/* 버튼 그림자 컨테이너 */
.button-shadow {
  --shadow-cuttoff-fix: 2em;
  position: absolute;
  width: calc(100% + var(--shadow-cuttoff-fix));
  height: calc(100% + var(--shadow-cuttoff-fix));
  top: calc(0% - var(--shadow-cuttoff-fix) / 2);
  left: calc(0% - var(--shadow-cuttoff-fix) / 2);
  filter: blur(clamp(2px, 0.125em, 12px));
  overflow: visible;
  pointer-events: none;
}

/* 그림자 */
.button-shadow::after {
  content: "";
  position: absolute;
  z-index: 0;
  inset: 0;
  border-radius: 999vw;
  background: linear-gradient(180deg, rgba(0, 0, 0, 0.2), rgba(0, 0, 0, 0.1));
  width: calc(100% - var(--shadow-cuttoff-fix) - 0.25em);
  height: calc(100% - var(--shadow-cuttoff-fix) - 0.25em);
  top: calc(var(--shadow-cuttoff-fix) - 0.5em);
  left: calc(var(--shadow-cuttoff-fix) - 0.875em);
  padding: 0.125em;
  box-sizing: border-box;
  mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
  mask-composite: exclude;
  transition: all 400ms cubic-bezier(0.25, 1, 0.5, 1);
  overflow: visible;
  opacity: 1;
}

/* 버튼 기본 스타일 */
.button-wrap button {
  --border-width: clamp(1px, 0.0625em, 4px);
  all: unset;
  cursor: pointer;
  position: relative;
  pointer-events: auto;
  z-index: 3;
  background: linear-gradient(
    -75deg,
    rgba(255, 255, 255, 0.05),
    rgba(255, 255, 255, 0.2),
    rgba(255, 255, 255, 0.05)
  );
  border-radius: 999vw;
  box-shadow: inset 0 0.125em 0.125em rgba(0, 0, 0, 0.05),
    inset 0 -0.125em 0.125em rgba(255, 255, 255, 0.5),
    0 0.25em 0.125em -0.125em rgba(0, 0, 0, 0.2),
    0 0 0.1em 0.25em inset rgba(255, 255, 255, 0.2),
    0 0 0 0 rgba(255, 255, 255, 1);
  backdrop-filter: blur(clamp(1px, 0.125em, 4px));
  transition: all 400ms cubic-bezier(0.25, 1, 0.5, 1);
}

.button-wrap button:hover {
  transform: scale(0.975);
  backdrop-filter: blur(0.01em);
  box-shadow: inset 0 0.125em 0.125em rgba(0, 0, 0, 0.05),
    inset 0 -0.125em 0.125em rgba(255, 255, 255, 0.5),
    0 0.15em 0.05em -0.1em rgba(0, 0, 0, 0.25),
    0 0 0.05em 0.1em inset rgba(255, 255, 255, 0.5),
    0 0 0 0 rgba(255, 255, 255, 1);
}

/* 버튼 텍스트 */
.button-wrap button span {
  position: relative;
  display: block;
  user-select: none;
  font-family: "Inter", sans-serif;
  letter-spacing: -0.05em;
  font-weight: 500;
  font-size: 14px;
  color: rgba(50, 50, 50, 1);
  text-shadow: 0em 0.25em 0.05em rgba(0, 0, 0, 0.1);
  transition: all 400ms cubic-bezier(0.25, 1, 0.5, 1);
  padding-inline: 1.2em;
  padding-block: 0.7em;
  white-space: nowrap;
}

.button-wrap button:hover span {
  text-shadow: 0.025em 0.025em 0.025em rgba(0, 0, 0, 0.12);
}

.action-buttons {
  display: flex;
  gap: 15px;
}

/* 그레이 테마 (목록으로 버튼) */
.button-wrap.back-theme button {
  background: linear-gradient(
    -75deg,
    rgba(107, 114, 128, 0.05),
    rgba(107, 114, 128, 0.2),
    rgba(107, 114, 128, 0.05)
  );
}

.button-wrap.back-theme button span {
  color: rgba(55, 65, 81, 1);
}

.button-wrap.back-theme button span::after {
  background: linear-gradient(
    var(--angle-2),
    rgba(107, 114, 128, 0) 0%,
    rgba(107, 114, 128, 0.5) 40% 50%,
    rgba(107, 114, 128, 0) 55%
  );
}

.button-wrap.back-theme button::after {
  background: conic-gradient(
      from var(--angle-1) at 50% 50%,
      rgba(107, 114, 128, 0.5),
      rgba(107, 114, 128, 0) 5% 40%,
      rgba(107, 114, 128, 0.5) 50%,
      rgba(107, 114, 128, 0) 60% 95%,
      rgba(107, 114, 128, 0.5)
    ),
    linear-gradient(180deg, rgba(107, 114, 128, 0.3), rgba(107, 114, 128, 0.3));
}

/* 블루 테마 (수정 버튼) */
.button-wrap.edit-theme button {
  background: linear-gradient(
    -75deg,
    rgba(59, 130, 246, 0.05),
    rgba(59, 130, 246, 0.2),
    rgba(59, 130, 246, 0.05)
  );
}

.button-wrap.edit-theme button span {
  color: rgba(29, 78, 216, 1);
}

.button-wrap.edit-theme button span::after {
  background: linear-gradient(
    var(--angle-2),
    rgba(59, 130, 246, 0) 0%,
    rgba(59, 130, 246, 0.5) 40% 50%,
    rgba(59, 130, 246, 0) 55%
  );
}

.button-wrap.edit-theme button::after {
  background: conic-gradient(
      from var(--angle-1) at 50% 50%,
      rgba(59, 130, 246, 0.5),
      rgba(59, 130, 246, 0) 5% 40%,
      rgba(59, 130, 246, 0.5) 50%,
      rgba(59, 130, 246, 0) 60% 95%,
      rgba(59, 130, 246, 0.5)
    ),
    linear-gradient(180deg, rgba(59, 130, 246, 0.3), rgba(59, 130, 246, 0.3));
}

/* 레드 테마 (삭제 버튼) */
.button-wrap.delete-theme button {
  background: linear-gradient(
    -75deg,
    rgba(239, 68, 68, 0.05),
    rgba(239, 68, 68, 0.2),
    rgba(239, 68, 68, 0.05)
  );
}

.button-wrap.delete-theme button span {
  color: rgba(185, 28, 28, 1);
}

.button-wrap.delete-theme button span::after {
  background: linear-gradient(
    var(--angle-2),
    rgba(239, 68, 68, 0) 0%,
    rgba(239, 68, 68, 0.5) 40% 50%,
    rgba(239, 68, 68, 0) 55%
  );
}

.button-wrap.delete-theme button::after {
  background: conic-gradient(
      from var(--angle-1) at 50% 50%,
      rgba(239, 68, 68, 0.5),
      rgba(239, 68, 68, 0) 5% 40%,
      rgba(239, 68, 68, 0.5) 50%,
      rgba(239, 68, 68, 0) 60% 95%,
      rgba(239, 68, 68, 0.5)
    ),
    linear-gradient(180deg, rgba(239, 68, 68, 0.3), rgba(239, 68, 68, 0.3));
}

/* 텍스트 글로우 효과 (공통) */
.button-wrap button span::after {
  content: "";
  display: block;
  position: absolute;
  z-index: 1;
  width: calc(100% - var(--border-width));
  height: calc(100% - var(--border-width));
  top: calc(0% + var(--border-width) / 2);
  left: calc(0% + var(--border-width) / 2);
  box-sizing: border-box;
  border-radius: 999vw;
  overflow: clip;
  background: linear-gradient(
    var(--angle-2),
    rgba(255, 255, 255, 0) 0%,
    rgba(255, 255, 255, 0.5) 40% 50%,
    rgba(255, 255, 255, 0) 55%
  );
  z-index: 3;
  mix-blend-mode: screen;
  pointer-events: none;
  background-size: 200% 200%;
  background-position: 0% 50%;
  background-repeat: no-repeat;
  transition: background-position 500ms cubic-bezier(0.25, 1, 0.5, 1),
    --angle-2 500ms cubic-bezier(0.25, 1, 0.5, 1);
}

.button-wrap button:hover span::after {
  background-position: 25% 50%;
}

.button-wrap button:active span::after {
  background-position: 50% 15%;
  --angle-2: -15deg;
}

/* 버튼 테두리 (공통) */
.button-wrap button::after {
  content: "";
  position: absolute;
  z-index: 1;
  inset: 0;
  border-radius: 999vw;
  width: calc(100% + var(--border-width));
  height: calc(100% + var(--border-width));
  top: calc(0% - var(--border-width) / 2);
  left: calc(0% - var(--border-width) / 2);
  padding: var(--border-width);
  box-sizing: border-box;
  background: conic-gradient(
      from var(--angle-1) at 50% 50%,
      rgba(0, 0, 0, 0.5),
      rgba(0, 0, 0, 0) 5% 40%,
      rgba(0, 0, 0, 0.5) 50%,
      rgba(0, 0, 0, 0) 60% 95%,
      rgba(0, 0, 0, 0.5)
    ),
    linear-gradient(180deg, rgba(255, 255, 255, 0.5), rgba(255, 255, 255, 0.5));
  mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
  mask-composite: exclude;
  transition: all 400ms cubic-bezier(0.25, 1, 0.5, 1),
    --angle-1 500ms ease;
  box-shadow: inset 0 0 0 calc(var(--border-width) / 2) rgba(255, 255, 255, 0.5);
}

.button-wrap button:hover::after {
  --angle-1: -125deg;
}

.button-wrap button:active::after {
  --angle-1: -75deg;
}

/* 그림자 호버 효과 */
.button-wrap:has(button:hover) .button-shadow {
  filter: blur(clamp(2px, 0.0625em, 6px));
  transition: filter 400ms cubic-bezier(0.25, 1, 0.5, 1);
}

.button-wrap:has(button:hover) .button-shadow::after {
  top: calc(var(--shadow-cuttoff-fix) - 0.875em);
  opacity: 1;
}

/* 3D 회전 효과 */
.button-wrap:has(button:active) {
  transform: rotate3d(1, 0, 0, 25deg);
}

.button-wrap:has(button:active) button {
  box-shadow: inset 0 0.125em 0.125em rgba(0, 0, 0, 0.05),
    inset 0 -0.125em 0.125em rgba(255, 255, 255, 0.5),
    0 0.125em 0.125em -0.125em rgba(0, 0, 0, 0.2),
    0 0 0.1em 0.25em inset rgba(255, 255, 255, 0.2),
    0 0.225em 0.05em 0 rgba(0, 0, 0, 0.05),
    0 0.25em 0 0 rgba(255, 255, 255, 0.75),
    inset 0 0.25em 0.05em 0 rgba(0, 0, 0, 0.15);
}

.button-wrap:has(button:active) .button-shadow {
  filter: blur(clamp(2px, 0.125em, 12px));
}

.button-wrap:has(button:active) .button-shadow::after {
  top: calc(var(--shadow-cuttoff-fix) - 0.5em);
  opacity: 0.75;
}

.button-wrap:has(button:active) span {
  text-shadow: 0.025em 0.25em 0.05em rgba(0, 0, 0, 0.12);
}

/* 모바일 디바이스 대응 */
@media (hover: none) and (pointer: coarse) {
  .button-wrap button span::after,
  .button-wrap button:active span::after {
    --angle-2: -45deg;
  }
  
  .button-wrap button::after,
  .button-wrap button:hover::after,
  .button-wrap button:active::after {
    --angle-1: -75deg;
  }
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