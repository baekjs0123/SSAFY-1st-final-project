<template>
  <div class="verification-container">
    <div class="verification-card">
      <div class="card-header">
        <div class="icon-wrapper">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor" class="verification-icon">
            <path stroke-linecap="round" stroke-linejoin="round" d="M21.75 6.75v10.5a2.25 2.25 0 01-2.25 2.25h-15a2.25 2.25 0 01-2.25-2.25V6.75m19.5 0A2.25 2.25 0 0019.5 4.5h-15a2.25 2.25 0 00-2.25 2.25m19.5 0v.243a2.25 2.25 0 01-1.07 1.916l-7.5 4.615a2.25 2.25 0 01-2.36 0L3.32 8.91a2.25 2.25 0 01-1.07-1.916V6.75" />
          </svg>
        </div>
        <h2 class="title">이메일 인증</h2>
        <p class="subtitle">
          <span class="email-highlight">{{ verificationData.email }}</span>로 
          <br>인증 코드를 발송했습니다
        </p>
      </div>
      
      <form @submit.prevent="handleVerification" class="verification-form">
        <div class="form-group">
          <label for="verification_code">인증 코드 (6자리)</label>
          <div class="code-input-wrapper">
            <input
              v-for="(digit, index) in verificationCode"
              :key="index"
              :ref="el => { if (el) codeInputs[index] = el }"
              v-model="verificationCode[index]"
              type="text"
              maxlength="1"
              class="code-input"
              :class="{ 'error': hasError }"
              @input="handleInput(index, $event)"
              @keydown="handleKeydown(index, $event)"
              @paste="handlePaste"
              :disabled="isLoading"
            />
          </div>
        </div>

        <div v-if="errorMessage" class="error-message">
          {{ errorMessage }}
        </div>

        <div class="timer-section" v-if="timeLeft > 0">
          <p class="timer-text">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor" class="timer-icon">
              <path stroke-linecap="round" stroke-linejoin="round" d="M12 6v6h4.5m4.5 0a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            {{ formatTime(timeLeft) }} 후 만료
          </p>
        </div>

        <button type="submit" class="verify-btn" :disabled="isLoading || !isCodeComplete">
          <span v-if="isLoading" class="loading-spinner"></span>
          {{ isLoading ? '인증 중...' : '인증하기' }}
        </button>

        <div class="resend-section">
          <p class="resend-text">
            이메일을 받지 못하셨나요?
          </p>
          <button 
            type="button" 
            @click="handleResendCode" 
            class="resend-btn"
            :disabled="isLoading || timeLeft > 240"
          >
            {{ timeLeft > 240 ? `${formatTime(timeLeft - 240)} 후 재발송 가능` : '인증 코드 재발송' }}
          </button>
        </div>

        <div class="back-section">
          <button type="button" @click="goBackToLogin" class="back-btn">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" d="M15.75 19.5L8.25 12l7.5-7.5" />
            </svg>
            로그인으로 돌아가기
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '../stores/authStore'
import { showSuccess } from '@/utils/notifications'
import axios from 'axios'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

// 인증 데이터
const verificationData = reactive({
  userId: route.query.userId || '',
  email: route.query.email || ''
})

// 인증 코드 입력
const verificationCode = ref(['', '', '', '', '', ''])
const codeInputs = ref([])
const isLoading = ref(false)
const errorMessage = ref('')
const hasError = ref(false)

// 타이머
const timeLeft = ref(300) // 5분 = 300초
let timer = null

// 계산된 속성
const isCodeComplete = computed(() => {
  return verificationCode.value.every(digit => digit.length === 1)
})

// 라이프사이클
onMounted(() => {
  // URL 파라미터 검증
  if (!verificationData.userId || !verificationData.email) {
    router.push('/login')
    return
  }
  
  // 타이머 시작
  startTimer()
  
  // 첫 번째 입력 필드에 포커스
  if (codeInputs.value[0]) {
    codeInputs.value[0].focus()
  }
})

onUnmounted(() => {
  if (timer) {
    clearInterval(timer)
  }
})

// 메서드들
const startTimer = () => {
  timer = setInterval(() => {
    if (timeLeft.value > 0) {
      timeLeft.value--
    } else {
      clearInterval(timer)
      errorMessage.value = '인증 코드가 만료되었습니다. 다시 로그인해주세요.'
    }
  }, 1000)
}

const formatTime = (seconds) => {
  const minutes = Math.floor(seconds / 60)
  const remainingSeconds = seconds % 60
  return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`
}

const handleInput = (index, event) => {
  const value = event.target.value
  
  // 숫자만 허용
  if (!/^\d*$/.test(value)) {
    event.target.value = verificationCode.value[index]
    return
  }
  
  verificationCode.value[index] = value
  hasError.value = false
  errorMessage.value = ''
  
  // 자동으로 다음 필드로 이동
  if (value && index < 5) {
    codeInputs.value[index + 1]?.focus()
  }
}

const handleKeydown = (index, event) => {
  // 백스페이스 처리
  if (event.key === 'Backspace' && !verificationCode.value[index] && index > 0) {
    codeInputs.value[index - 1]?.focus()
  }
  
  // 화살표 키 처리
  if (event.key === 'ArrowLeft' && index > 0) {
    codeInputs.value[index - 1]?.focus()
  }
  if (event.key === 'ArrowRight' && index < 5) {
    codeInputs.value[index + 1]?.focus()
  }
}

const handlePaste = (event) => {
  event.preventDefault()
  const pastedData = event.clipboardData.getData('text').replace(/\D/g, '').slice(0, 6)
  
  for (let i = 0; i < pastedData.length; i++) {
    verificationCode.value[i] = pastedData[i]
  }
  
  if (pastedData.length > 0) {
    const nextIndex = Math.min(pastedData.length, 5)
    codeInputs.value[nextIndex]?.focus()
  }
}

const handleVerification = async () => {
  if (!isCodeComplete.value) {
    errorMessage.value = '6자리 인증 코드를 모두 입력해주세요.'
    hasError.value = true
    return
  }
  
  isLoading.value = true
  errorMessage.value = ''
  
  try {
    const code = verificationCode.value.join('')
    const response = await axios.post('http://localhost:8000/accounts/verify-email/', {
      user_id: verificationData.userId,
      verification_code: code
    })
    
    if (response.data.tokens) {
      // 토큰 저장
      authStore.setTokens(response.data.tokens.access, response.data.tokens.refresh)
      authStore.user = response.data.user
      
      // 성공 메시지
      showSuccess(response.data.message)
      
      // 메인 페이지로 이동
      router.push('/')
    }
  } catch (error) {
    console.error('인증 오류:', error)
    hasError.value = true
    errorMessage.value = error.response?.data?.error || '인증에 실패했습니다. 다시 시도해주세요.'
    
    // 입력 필드 초기화
    verificationCode.value = ['', '', '', '', '', '']
    codeInputs.value[0]?.focus()
  } finally {
    isLoading.value = false
  }
}

const handleResendCode = async () => {
  if (timeLeft.value > 240) return // 1분이 지나지 않았으면 재발송 불가
  
  isLoading.value = true
  errorMessage.value = ''
  
  try {
    const response = await axios.post('http://localhost:8000/accounts/resend-code/', {
      user_id: verificationData.userId
    })
    
    // 타이머 리셋
    timeLeft.value = 300
    if (timer) clearInterval(timer)
    startTimer()
    
    showSuccess(response.data.message)
  } catch (error) {
    console.error('재발송 오류:', error)
    errorMessage.value = error.response?.data?.error || '인증 코드 재발송에 실패했습니다.'
  } finally {
    isLoading.value = false
  }
}

const goBackToLogin = () => {
  router.push('/login')
}
</script>

<style scoped>
.verification-container {
  min-height: calc(100vh - 70px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.verification-card {
  background: linear-gradient(145deg, rgba(17, 24, 39, 0.9), rgba(31, 41, 55, 0.9));
  backdrop-filter: blur(20px);
  border: 1px solid rgba(99, 102, 241, 0.3);
  border-radius: 24px;
  padding: 40px;
  width: 100%;
  max-width: 500px;
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5),
              0 0 0 1px rgba(255, 255, 255, 0.05);
}

.card-header {
  text-align: center;
  margin-bottom: 32px;
}

.icon-wrapper {
  margin-bottom: 16px;
}

.verification-icon {
  width: 64px;
  height: 64px;
  color: #6366f1;
  margin: 0 auto;
}

.title {
  font-size: 2rem;
  font-weight: 700;
  background: linear-gradient(135deg, #6366f1, #a855f7);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: 8px;
}

.subtitle {
  color: var(--text-secondary);
  font-size: 1rem;
  line-height: 1.5;
}

.email-highlight {
  color: #6366f1;
  font-weight: 600;
}

.verification-form {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.form-group label {
  color: var(--text-primary);
  font-weight: 500;
  text-align: center;
}

.code-input-wrapper {
  display: flex;
  gap: 12px;
  justify-content: center;
}

.code-input {
  width: 50px;
  height: 50px;
  text-align: center;
  font-size: 1.5rem;
  font-weight: 600;
  background: rgba(255, 255, 255, 0.1);
  border: 2px solid rgba(99, 102, 241, 0.3);
  border-radius: 12px;
  color: var(--text-primary);
  transition: all 0.3s ease;
}

.code-input:focus {
  outline: none;
  border-color: #6366f1;
  background: rgba(99, 102, 241, 0.1);
  box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
}

.code-input.error {
  border-color: #ef4444;
  background: rgba(239, 68, 68, 0.1);
}

.timer-section {
  text-align: center;
}

.timer-text {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  color: #f59e0b;
  font-weight: 500;
  margin: 0;
}

.timer-icon {
  width: 20px;
  height: 20px;
}

.verify-btn {
  background: linear-gradient(135deg, #6366f1, #a855f7);
  color: white;
  border: none;
  border-radius: 12px;
  padding: 16px 24px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.verify-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 10px 25px rgba(99, 102, 241, 0.3);
}

.verify-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}

.resend-section {
  text-align: center;
  padding: 16px 0;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.resend-text {
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.resend-btn {
  background: none;
  border: 1px solid rgba(99, 102, 241, 0.5);
  color: #6366f1;
  border-radius: 8px;
  padding: 8px 16px;
  font-size: 0.9rem;
  cursor: pointer;
  transition: all 0.3s ease;
}

.resend-btn:hover:not(:disabled) {
  background: rgba(99, 102, 241, 0.1);
}

.resend-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.back-section {
  text-align: center;
}

.back-btn {
  background: none;
  border: none;
  color: var(--text-secondary);
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0 auto;
  padding: 8px;
  font-size: 0.9rem;
  cursor: pointer;
  transition: color 0.3s ease;
}

.back-btn:hover {
  color: var(--text-primary);
}

.back-btn svg {
  width: 16px;
  height: 16px;
}

.error-message {
  background: linear-gradient(135deg, rgba(239, 68, 68, 0.1), rgba(220, 38, 38, 0.1));
  border: 1px solid rgba(239, 68, 68, 0.3);
  color: #fca5a5;
  padding: 12px 16px;
  border-radius: 8px;
  text-align: center;
  font-size: 0.9rem;
}

.loading-spinner {
  width: 16px;
  height: 16px;
  border: 2px solid transparent;
  border-top: 2px solid currentColor;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* 반응형 디자인 */
@media (max-width: 480px) {
  .verification-card {
    padding: 24px;
  }
  
  .code-input-wrapper {
    gap: 8px;
  }
  
  .code-input {
    width: 40px;
    height: 40px;
    font-size: 1.2rem;
  }
}
</style> 