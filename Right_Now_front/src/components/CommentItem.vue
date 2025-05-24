<template>
  <div class="comment-item">
    <!-- 댓글 내용 -->
    <div class="comment-content">
      <div class="comment-header">
        <span class="author">{{ comment.author.display_name }}</span>
        <span class="date">{{ formatDate(comment.created_at) }}</span>
        <div v-if="comment.can_edit || comment.can_delete" class="comment-actions">
          <button v-if="comment.can_edit" @click="startEdit" class="edit-btn">수정</button>
          <button v-if="comment.can_delete" @click="deleteComment" class="delete-btn">삭제</button>
        </div>
      </div>
      
      <!-- 댓글 본문 (수정 모드가 아닐 때) -->
      <div v-if="!isEditing" class="comment-body">
        <p class="comment-text">{{ comment.content }}</p>
        <div class="comment-footer">
          <button v-if="authStore.isAuthenticated && !comment.is_reply" @click="toggleReply" class="reply-btn">
            답글
          </button>
        </div>
      </div>
      
      <!-- 댓글 수정 폼 -->
      <div v-else class="edit-form">
        <textarea 
          v-model="editContent" 
          rows="3"
          class="edit-input"
        ></textarea>
        <div class="edit-actions">
          <button @click="saveEdit" class="save-btn">저장</button>
          <button @click="cancelEdit" class="cancel-btn">취소</button>
        </div>
      </div>
    </div>

    <!-- 답글 작성 폼 -->
    <div v-if="showReplyForm" class="reply-form">
      <div class="form-header">
        <span class="current-user">{{ authStore.displayName }}</span>
        <span class="reply-to">→ {{ comment.author.display_name }}님에게 답글</span>
      </div>
      <textarea 
        v-model="replyContent" 
        placeholder="답글을 입력하세요..."
        rows="3"
        class="reply-input"
      ></textarea>
      <div class="form-actions">
        <button @click="submitReply" :disabled="!replyContent.trim()" class="submit-btn">
          답글 작성
        </button>
        <button @click="cancelReply" class="cancel-btn">취소</button>
      </div>
    </div>

    <!-- 답글 목록 -->
    <div v-if="comment.replies && comment.replies.length > 0" class="replies-list">
      <CommentItem 
        v-for="reply in comment.replies" 
        :key="reply.id"
        :comment="reply"
        @edit="$emit('edit', $event.commentId, $event.content)"
        @delete="$emit('delete', $event)"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useAuthStore } from '@/stores/authStore'

// Props & Emits
const props = defineProps({
  comment: {
    type: Object,
    required: true
  }
})

const emit = defineEmits(['reply', 'edit', 'delete'])

// Store
const authStore = useAuthStore()

// 반응형 데이터
const isEditing = ref(false)
const editContent = ref('')
const showReplyForm = ref(false)
const replyContent = ref('')

// 수정 시작
const startEdit = () => {
  isEditing.value = true
  editContent.value = props.comment.content
}

// 수정 저장
const saveEdit = () => {
  if (!editContent.value.trim()) return
  
  emit('edit', props.comment.id, editContent.value.trim())
  isEditing.value = false
}

// 수정 취소
const cancelEdit = () => {
  isEditing.value = false
  editContent.value = ''
}

// 댓글 삭제
const deleteComment = () => {
  emit('delete', props.comment.id)
}

// 답글 폼 토글
const toggleReply = () => {
  showReplyForm.value = !showReplyForm.value
  if (showReplyForm.value) {
    replyContent.value = ''
  }
}

// 답글 작성
const submitReply = () => {
  if (!replyContent.value.trim()) return
  
  emit('reply', props.comment.id, replyContent.value.trim())
  showReplyForm.value = false
  replyContent.value = ''
}

// 답글 취소
const cancelReply = () => {
  showReplyForm.value = false
  replyContent.value = ''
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
</script>

<style scoped>
.comment-item {
  border-left: 3px solid #e9ecef;
  padding-left: 20px;
  margin-bottom: 15px;
}

.comment-item:last-child {
  margin-bottom: 0;
}

/* 답글은 들여쓰기 */
.replies-list .comment-item {
  margin-left: 30px;
  border-left-color: #3498db;
  background: #f8f9fa;
  border-radius: 8px;
  padding: 15px;
  margin-top: 15px;
}

.comment-content {
  background: white;
  border-radius: 8px;
  padding: 15px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.comment-header {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 10px;
  flex-wrap: wrap;
}

.author {
  font-weight: 600;
  color: #2c3e50;
}

.date {
  color: #7f8c8d;
  font-size: 14px;
}

.comment-actions {
  margin-left: auto;
  display: flex;
  gap: 8px;
}

.edit-btn, .delete-btn {
  padding: 4px 8px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
  font-weight: 500;
}

.edit-btn {
  background: #17a2b8;
  color: white;
}

.edit-btn:hover {
  background: #138496;
}

.delete-btn {
  background: #dc3545;
  color: white;
}

.delete-btn:hover {
  background: #c82333;
}

.comment-body {
  margin-bottom: 10px;
}

.comment-text {
  color: #2c3e50;
  line-height: 1.6;
  margin-bottom: 10px;
  word-break: break-word;
}

.comment-footer {
  text-align: right;
}

.reply-btn {
  padding: 6px 12px;
  background: #6c757d;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
  font-weight: 500;
}

.reply-btn:hover {
  background: #5a6268;
}

.edit-form {
  margin-top: 10px;
}

.edit-input {
  width: 100%;
  border: 2px solid #e9ecef;
  border-radius: 6px;
  padding: 10px;
  font-size: 14px;
  resize: vertical;
  font-family: inherit;
  margin-bottom: 10px;
}

.edit-input:focus {
  outline: none;
  border-color: #3498db;
}

.edit-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
}

.save-btn {
  padding: 6px 12px;
  background: #28a745;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
  font-weight: 500;
}

.save-btn:hover {
  background: #218838;
}

.cancel-btn {
  padding: 6px 12px;
  background: #6c757d;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
  font-weight: 500;
}

.cancel-btn:hover {
  background: #5a6268;
}

.reply-form {
  margin-top: 15px;
  background: #f8f9fa;
  border-radius: 8px;
  padding: 15px;
  border: 1px solid #e9ecef;
}

.form-header {
  margin-bottom: 10px;
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px;
}

.current-user {
  font-weight: 600;
  color: #2c3e50;
}

.reply-to {
  color: #7f8c8d;
}

.reply-input {
  width: 100%;
  border: 2px solid #e9ecef;
  border-radius: 6px;
  padding: 10px;
  font-size: 14px;
  resize: vertical;
  font-family: inherit;
  margin-bottom: 10px;
}

.reply-input:focus {
  outline: none;
  border-color: #3498db;
}

.form-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
}

.submit-btn {
  padding: 8px 16px;
  background: #3498db;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
}

.submit-btn:hover:not(:disabled) {
  background: #2980b9;
}

.submit-btn:disabled {
  background: #bdc3c7;
  cursor: not-allowed;
}

.replies-list {
  margin-top: 15px;
}

@media (max-width: 768px) {
  .replies-list .comment-item {
    margin-left: 15px;
    padding: 10px;
  }
  
  .comment-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }
  
  .comment-actions {
    margin-left: 0;
  }
}
</style> 