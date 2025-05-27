<template>
  <div class="board-form-container">
    <!-- 헤더 -->
    <div class="form-header">
      <h1 class="form-title">
        {{ isEdit ? '✏️ 게시글 수정' : '✏️ 새 게시글 작성' }}
      </h1>
      <p class="form-subtitle">
        {{ isEdit ? '게시글을 수정해보세요' : '새로운 게시글을 작성해보세요' }}
      </p>
    </div>

    <!-- 로딩 -->
    <div v-if="loading" class="loading">
      <div class="spinner"></div>
      <p>{{ isEdit ? '게시글을 불러오는 중...' : '처리 중...' }}</p>
    </div>

    <!-- 게시글 폼 -->
    <form v-else @submit.prevent="submitForm" class="board-form">
      <div class="form-section">
        <!-- 카테고리 선택 -->
        <div class="form-group">
          <label for="category" class="form-label">카테고리 *</label>
          <select 
            id="category" 
            v-model="formData.category" 
            required 
            class="form-select"
          >
            <option value="">카테고리를 선택하세요</option>
            <option v-for="category in categories" :key="category.value" :value="category.value">
              {{ category.label }}
            </option>
          </select>
        </div>

        <!-- 제목 입력 -->
        <div class="form-group">
          <label for="title" class="form-label">제목 *</label>
          <input 
            id="title"
            v-model="formData.title" 
            type="text" 
            placeholder="제목을 입력하세요 (최소 2글자)"
            required 
            maxlength="200"
            class="form-input"
            @input="handleInput"
            @keyup="handleInput"
            @blur="handleInput"
            @compositionstart="handleCompositionStart"
            @compositionend="handleCompositionEnd"
          >
          <div class="char-count">{{ formData.title.length }}/200</div>
        </div>

        <!-- 내용 입력 -->
        <div class="form-group">
          <label for="content" class="form-label">내용 *</label>
          <textarea 
            id="content"
            v-model="formData.content" 
            placeholder="내용을 입력하세요 (최소 2글자)"
            required 
            rows="12"
            class="form-textarea"
            @input="handleInput"
            @keyup="handleInput"
            @blur="handleInput"
            @compositionstart="handleCompositionStart"
            @compositionend="handleCompositionEnd"
          ></textarea>
          <div class="char-count">{{ formData.content.length }}글자</div>
        </div>
      </div>

      <!-- 폼 액션 -->
      <div class="form-actions">
        <button 
          type="button" 
          @click="$router.back()" 
          class="cancel-btn"
        >
          취소
        </button>
        <button 
          type="submit" 
          :disabled="!isFormValid || submitting"
          class="submit-btn"
        >
          {{ submitting ? '처리 중...' : (isEdit ? '수정' : '작성') }}
        </button>
      </div>
    </form>

    <!-- 에러 메시지 -->
    <div v-if="error" class="error-message">
      <p>❌ {{ error }}</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, watch, nextTick } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { boardApi } from '@/data/boardApi'
import { showSuccess } from '@/components/NotificationSystem.vue'

const router = useRouter()
const route = useRoute()

// 반응형 데이터
const loading = ref(false)
const submitting = ref(false)
const error = ref('')
const categories = ref([])
const formData = ref({
  title: '',
  content: '',
  category: ''
})
const forceUpdate = ref(0) // 강제 업데이트를 위한 플래그
const isComposing = ref(false) // 한글 조합 중인지 여부

// 계산된 속성
const isEdit = computed(() => route.name === 'BoardEdit')
const isFormValid = computed(() => {
  // forceUpdate를 참조하여 강제 재계산 트리거
  forceUpdate.value
  
  // 한글 조합 중일 때는 더 관대한 검증 적용
  if (isComposing.value) {
    return formData.value.title.trim().length >= 1 &&
           formData.value.content.trim().length >= 1 &&
           formData.value.category
  }
  
  // 일반적인 경우
  return formData.value.title.trim().length >= 2 &&
         formData.value.content.trim().length >= 2 &&
         formData.value.category
})

// 한글 조합 처리 함수들
const handleInput = (event) => {
  // 일반 입력 시에도 약간의 지연 후 업데이트
  nextTick(() => {
    forceUpdate.value += 1
  })
}

const handleCompositionStart = () => {
  // 한글 조합 시작
  isComposing.value = true
  nextTick(() => {
    forceUpdate.value += 1
  })
}

const handleCompositionEnd = () => {
  // 한글 조합이 완료되면 강제로 유효성 검사 재계산
  isComposing.value = false
  nextTick(() => {
    forceUpdate.value += 1
  })
}

// formData 변경 감시 (가장 확실한 방법)
watch(() => formData.value.title, (newVal) => {
  nextTick(() => {
    forceUpdate.value += 1
  })
}, { immediate: true })

watch(() => formData.value.content, (newVal) => {
  nextTick(() => {
    forceUpdate.value += 1
  })
}, { immediate: true })

watch(() => formData.value.category, (newVal) => {
  nextTick(() => {
    forceUpdate.value += 1
  })
}, { immediate: true })

// 카테고리 목록 로드
const loadCategories = async () => {
  try {
    const response = await boardApi.getCategories()
    categories.value = response.data
  } catch (err) {
    console.error('카테고리 로드 실패:', err)
    error.value = '카테고리를 불러오는 중 오류가 발생했습니다.'
  }
}

// 게시글 로드 (수정 시)
const loadBoard = async () => {
  if (!isEdit.value) return
  
  try {
    loading.value = true
    const response = await boardApi.getBoard(route.params.id)
    const board = response.data
    
    // 권한 확인
    if (!board.can_edit) {
      error.value = '이 게시글을 수정할 권한이 없습니다.'
      return
    }
    
    formData.value = {
      title: board.title,
      content: board.content,
      category: board.category
    }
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

// 폼 제출
const submitForm = async () => {
  if (!isFormValid.value) return
  
  try {
    submitting.value = true
    error.value = ''
    
    const data = {
      title: formData.value.title.trim(),
      content: formData.value.content.trim(),
      category: formData.value.category
    }
    
    let response
    if (isEdit.value) {
      response = await boardApi.updateBoard(route.params.id, data)
      showSuccess('게시글이 수정되었습니다.')
    } else {
      response = await boardApi.createBoard(data)
      showSuccess('게시글이 작성되었습니다.')
    }
    
    // 상세 페이지로 이동
    const boardId = isEdit.value ? route.params.id : response.data.id
    router.push(`/board/${boardId}`)
    
  } catch (err) {
    console.error('게시글 저장 실패:', err)
    
    if (err.response?.data) {
      // 서버 검증 오류 처리
      const errors = err.response.data
      if (typeof errors === 'object') {
        const errorMessages = Object.values(errors).flat()
        error.value = errorMessages.join(', ')
      } else {
        error.value = errors
      }
    } else {
      error.value = isEdit.value ? 
        '게시글 수정 중 오류가 발생했습니다.' : 
        '게시글 작성 중 오류가 발생했습니다.'
    }
  } finally {
    submitting.value = false
  }
}

// 컴포넌트 마운트
onMounted(async () => {
  await loadCategories()
  await loadBoard()
})
</script>

<style scoped>
.board-form-container {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
}

.form-header {
  text-align: center;
  margin-bottom: 40px;
}

.form-title {
  font-size: 2.2em;
  color: #2c3e50;
  margin-bottom: 10px;
  font-weight: 700;
}

.form-subtitle {
  color: #7f8c8d;
  font-size: 1.1em;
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

.board-form {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  overflow: hidden;
}

.form-section {
  padding: 30px;
}

.form-group {
  margin-bottom: 25px;
}

.form-group:last-child {
  margin-bottom: 0;
}

.form-label {
  display: block;
  margin-bottom: 8px;
  font-weight: 600;
  color: #2c3e50;
  font-size: 16px;
}

.form-select,
.form-input,
.form-textarea {
  width: 100%;
  border: 2px solid #e9ecef;
  border-radius: 8px;
  padding: 12px 16px;
  font-size: 16px;
  font-family: inherit;
  transition: border-color 0.3s;
}

.form-select:focus,
.form-input:focus,
.form-textarea:focus {
  outline: none;
  border-color: #3498db;
}

.form-select {
  cursor: pointer;
  background: white;
}

.form-input {
  height: 50px;
}

.form-textarea {
  resize: vertical;
  min-height: 300px;
  line-height: 1.6;
}

.char-count {
  text-align: right;
  margin-top: 5px;
  font-size: 14px;
  color: #7f8c8d;
}

.form-actions {
  padding: 25px 30px;
  background: #f8f9fa;
  display: flex;
  gap: 15px;
  justify-content: center;
}

.cancel-btn,
.submit-btn {
  padding: 12px 30px;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  min-width: 120px;
}

.cancel-btn {
  background: #6c757d;
  color: white;
}

.cancel-btn:hover {
  background: #5a6268;
}

.submit-btn {
  background: #28a745;
  color: white;
}

.submit-btn:hover:not(:disabled) {
  background: #218838;
}

.submit-btn:disabled {
  background: #bdc3c7;
  cursor: not-allowed;
}

.error-message {
  margin-top: 20px;
  padding: 20px;
  background: #ffe6e6;
  border: 1px solid #ffcccc;
  border-radius: 8px;
  color: #e74c3c;
  text-align: center;
}

/* 폼 검증 스타일 */
.form-input:invalid,
.form-textarea:invalid,
.form-select:invalid {
  border-color: #e74c3c;
}

.form-input:valid,
.form-textarea:valid,
.form-select:valid {
  border-color: #27ae60;
}

@media (max-width: 768px) {
  .board-form-container {
    padding: 15px;
  }
  
  .form-section {
    padding: 20px;
  }
  
  .form-actions {
    padding: 20px;
    flex-direction: column;
  }
  
  .form-title {
    font-size: 1.8em;
  }
  
  .form-textarea {
    min-height: 250px;
  }
}
</style> 