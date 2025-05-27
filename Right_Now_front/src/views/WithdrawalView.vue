<template>
  <div class="withdrawal-container">
    <div class="withdrawal-card">
      <div class="header">
        <h1>회원탈퇴</h1>
        <p>정말 탈퇴하시겠습니까?</p>
      </div>

      <!-- 1단계: 탈퇴 확인 -->
      <div v-if="step === 1" class="step-content">
        <div class="warning-box">
          <h3>⚠️ 회원탈퇴 시 주의사항</h3>
          <ul>
            <li>탈퇴 시 모든 개인정보와 데이터가 영구적으로 삭제됩니다.</li>
            <li>가입한 금융상품이 있는 경우 탈퇴가 불가능합니다.</li>
            <li>탈퇴 후에는 동일한 계정으로 재가입이 어려울 수 있습니다.</li>
          </ul>
        </div>

        <div class="button-group">
          <button @click="checkSubscriptions" class="btn-primary" :disabled="loading">
            <span v-if="loading">확인 중...</span>
            <span v-else>예, 탈퇴하겠습니다</span>
          </button>
          <button @click="goBack" class="btn-secondary">아니오, 취소합니다</button>
        </div>
      </div>

      <!-- 2단계: 가입 상품 확인 결과 -->
      <div v-if="step === 2" class="step-content">
        <!-- 가입한 상품이 있는 경우 -->
        <div v-if="hasSubscriptions" class="subscription-warning">
          <h3>🚫 회원탈퇴 불가</h3>
          <p>{{ subscriptionMessage }}</p>
          
          <div class="subscription-list">
            <h4>가입한 상품 목록:</h4>
            <div v-for="subscription in subscriptions" :key="subscription.id" class="subscription-item">
              <div class="subscription-info">
                <span class="product-type">{{ subscription.product_type }}</span>
                <span class="product-name">{{ subscription.product_name }}</span>
                <span class="bank-name">{{ subscription.bank_name }}</span>
                <span class="subscribe-date">가입일: {{ subscription.subscribed_at }}</span>
              </div>
            </div>
          </div>

          <div class="button-group">
            <button @click="goBack" class="btn-primary">확인</button>
          </div>
        </div>

        <!-- 가입한 상품이 없는 경우 -->
        <div v-else class="verification-request">
          <h3>✅ 회원탈퇴 가능</h3>
          <p>{{ subscriptionMessage }}</p>
          <p>이메일 인증을 통해 회원탈퇴를 진행하겠습니다.</p>

          <div class="button-group">
            <button @click="requestVerification" class="btn-primary" :disabled="loading">
              <span v-if="loading">인증 코드 발송 중...</span>
              <span v-else>이메일 인증 진행</span>
            </button>
            <button @click="goBack" class="btn-secondary">취소</button>
          </div>
        </div>
      </div>

      <!-- 3단계: 이메일 인증 (EmailVerificationView와 동일한 디자인) -->
      <div v-if="step === 3" class="step-content">
        <div class="verification-card-inner">
          <div class="card-header">
            <div class="icon-wrapper">
              <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor" class="verification-icon">
                <path stroke-linecap="round" stroke-linejoin="round" d="M21.75 6.75v10.5a2.25 2.25 0 01-2.25 2.25h-15a2.25 2.25 0 01-2.25-2.25V6.75m19.5 0A2.25 2.25 0 0019.5 4.5h-15a2.25 2.25 0 00-2.25 2.25m19.5 0v.243a2.25 2.25 0 01-1.07 1.916l-7.5 4.615a2.25 2.25 0 01-2.36 0L3.32 8.91a2.25 2.25 0 01-1.07-1.916V6.75" />
              </svg>
            </div>
            <h3 class="verification-title">회원탈퇴 인증</h3>
            <p class="verification-subtitle">
              <span class="email-highlight">{{ userEmail }}</span>로 
              <br>인증 코드를 발송했습니다
            </p>
          </div>
          
          <form @submit.prevent="verifyCode" class="verification-form">
            <div class="form-group">
              <label for="verification_code">인증 코드 (6자리)</label>
              <div class="code-input-wrapper">
                <input
                  v-for="(digit, index) in verificationCodeArray"
                  :key="index"
                  :ref="el => { if (el) codeInputs[index] = el }"
                  v-model="verificationCodeArray[index]"
                  type="text"
                  maxlength="1"
                  class="code-input"
                  :class="{ 'error': hasError }"
                  @input="handleInput(index, $event)"
                  @keydown="handleKeydown(index, $event)"
                  @paste="handlePaste"
                  :disabled="loading"
                />
              </div>
            </div>

            <!-- 에러 메시지 (3단계용) -->
            <div v-if="errorMessage && step === 3" class="error-message-inline">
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

            <button type="submit" class="verify-btn" :disabled="loading || !isCodeComplete">
              <span v-if="loading" class="loading-spinner"></span>
              {{ loading ? '인증 중...' : '회원탈퇴 완료' }}
            </button>

            <div class="resend-section">
              <p class="resend-text">
                이메일을 받지 못하셨나요?
              </p>
              <button 
                type="button" 
                @click="requestVerification" 
                class="resend-btn"
                :disabled="loading || timeLeft > 240"
              >
                {{ timeLeft > 240 ? `${formatTime(timeLeft - 240)} 후 재발송 가능` : '인증 코드 재발송' }}
              </button>
            </div>

            <div class="back-section">
              <button type="button" @click="goBack" class="back-btn">
                <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M15.75 19.5L8.25 12l7.5-7.5" />
                </svg>
                취소
              </button>
            </div>
          </form>
        </div>
      </div>

      <!-- 에러 메시지 -->
      <div v-if="errorMessage && step !== 3" class="error-message">
        {{ errorMessage }}
      </div>

      <!-- 성공 메시지 -->
      <div v-if="successMessage && step !== 3" class="success-message">
        {{ successMessage }}
      </div>
    </div>

    <!-- 회원탈퇴 완료 모달 -->
    <div v-if="showSuccessModal" class="modal-overlay" @click="closeModal">
      <div class="modal-content" @click.stop>
        <div class="modal-icon">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor" class="success-icon">
            <path stroke-linecap="round" stroke-linejoin="round" d="M9 12.75L11.25 15 15 9.75M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
        </div>
        <h3 class="modal-title">회원탈퇴 완료</h3>
        <p class="modal-message">회원 탈퇴가 완료되었습니다</p>
        <p class="modal-sub-message">그동안 이용해 주셔서 감사합니다</p>
        <button @click="closeModal" class="modal-btn">확인</button>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'
import axios from 'axios'

export default {
  name: 'WithdrawalView',
  setup() {
    const router = useRouter()
    const authStore = useAuthStore()
    
    const step = ref(1)
    const loading = ref(false)
    const errorMessage = ref('')
    const successMessage = ref('')
    const hasError = ref(false)
    const showSuccessModal = ref(false)
    
    // 가입 상품 관련
    const hasSubscriptions = ref(false)
    const subscriptions = ref([])
    const subscriptionMessage = ref('')
    
    // 이메일 인증 관련
    const userEmail = ref('')
    const verificationCodeArray = ref(['', '', '', '', '', ''])
    const codeInputs = ref([])
    const timeLeft = ref(300) // 5분
    const timer = ref(null)
    const statusCheckTimer = ref(null)

    const API_URL = 'http://127.0.0.1:8000'

    // 계산된 속성
    const isCodeComplete = computed(() => {
      return verificationCodeArray.value.every(digit => digit.length === 1)
    })

    // 뒤로가기
    const goBack = () => {
      router.push('/profile')
    }

    // 모달 닫기 및 홈페이지로 이동
    const closeModal = () => {
      showSuccessModal.value = false
      router.push('/')
    }

    // 가입 상품 확인
    const checkSubscriptions = async () => {
      loading.value = true
      errorMessage.value = ''

      try {
        const response = await axios.post(`${API_URL}/accounts/check-subscriptions/`, {}, {
          headers: {
            Authorization: `Bearer ${authStore.accessToken}`
          }
        })

        hasSubscriptions.value = response.data.has_subscriptions
        subscriptionMessage.value = response.data.message
        
        if (response.data.has_subscriptions) {
          subscriptions.value = response.data.subscriptions
        }
        
        step.value = 2
      } catch (error) {
        console.error('가입 상품 확인 실패:', error)
        errorMessage.value = error.response?.data?.error || '가입 상품 확인 중 오류가 발생했습니다.'
      } finally {
        loading.value = false
      }
    }

    // 인증 코드 요청
    const requestVerification = async () => {
      loading.value = true
      errorMessage.value = ''

      try {
        const response = await axios.post(`${API_URL}/accounts/withdrawal/request/`, {}, {
          headers: {
            Authorization: `Bearer ${authStore.accessToken}`
          }
        })

        userEmail.value = response.data.email
        successMessage.value = response.data.message
        step.value = 3
        startTimer()
        startStatusCheck()
      } catch (error) {
        console.error('인증 코드 요청 실패:', error)
        errorMessage.value = error.response?.data?.error || '인증 코드 요청 중 오류가 발생했습니다.'
      } finally {
        loading.value = false
      }
    }

    // 인증 코드 검증 및 회원탈퇴
    const verifyCode = async () => {
      if (!isCodeComplete.value) {
        errorMessage.value = '6자리 인증 코드를 모두 입력해주세요.'
        hasError.value = true
        return
      }

      loading.value = true
      errorMessage.value = ''
      hasError.value = false

      try {
        const code = verificationCodeArray.value.join('')
        const response = await axios.post(`${API_URL}/accounts/withdrawal/verify/`, {
          verification_code: code
        }, {
          headers: {
            Authorization: `Bearer ${authStore.accessToken}`
          }
        })

        successMessage.value = response.data.message
        
        // 모달 표시
        showSuccessModal.value = true
        
        // 로그아웃 처리
        authStore.logout()

      } catch (error) {
        console.error('회원탈퇴 실패:', error)
        errorMessage.value = error.response?.data?.error || '인증 코드가 잘못되었거나 만료되었습니다.'
        hasError.value = true
        
        // 입력 필드 초기화
        verificationCodeArray.value = ['', '', '', '', '', '']
        if (codeInputs.value[0]) {
          codeInputs.value[0].focus()
        }
      } finally {
        loading.value = false
      }
    }

    // 인증 코드 입력 처리 (EmailVerificationView와 동일)
    const handleInput = (index, event) => {
      const value = event.target.value
      
      // 숫자만 허용
      if (!/^\d*$/.test(value)) {
        event.target.value = verificationCodeArray.value[index]
        return
      }
      
      verificationCodeArray.value[index] = value
      hasError.value = false
      errorMessage.value = ''
      
      // 자동으로 다음 필드로 이동
      if (value && index < 5) {
        codeInputs.value[index + 1]?.focus()
      }
    }

    const handleKeydown = (index, event) => {
      // 백스페이스 처리
      if (event.key === 'Backspace' && !verificationCodeArray.value[index] && index > 0) {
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
        verificationCodeArray.value[i] = pastedData[i]
      }
      
      if (pastedData.length > 0) {
        const nextIndex = Math.min(pastedData.length, 5)
        codeInputs.value[nextIndex]?.focus()
      }
    }

    // 시간 포맷팅
    const formatTime = (seconds) => {
      const minutes = Math.floor(seconds / 60)
      const remainingSeconds = seconds % 60
      return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`
    }

    // 타이머 시작
    const startTimer = () => {
      timeLeft.value = 300
      
      const tick = () => {
        timeLeft.value--
        if (timeLeft.value <= 0) {
          checkVerificationStatus() // 만료 시 서버에서 상태 확인
        } else {
          timer.value = setTimeout(tick, 1000) // 정확히 1초 후 다음 tick 실행
        }
      }
      
      timer.value = setTimeout(tick, 1000) // 첫 번째 tick을 1초 후 시작
    }

    // 인증 상태 확인 (서버에서 만료 체크)
    const checkVerificationStatus = async () => {
      try {
        const response = await axios.post(`${API_URL}/accounts/check-verification-status/`, {}, {
          headers: {
            Authorization: `Bearer ${authStore.accessToken}`
          }
        })

        if (response.data.expired) {
          errorMessage.value = response.data.message
          hasError.value = true
          // 만료된 경우 1단계로 돌아가기
          step.value = 1
          clearTimeout(timer.value)
        } else if (response.data.has_code) {
          // 서버에서 받은 남은 시간으로 동기화
          timeLeft.value = response.data.remaining_seconds
        }
      } catch (error) {
        console.error('인증 상태 확인 실패:', error)
      }
    }

    // 상태 체크 타이머 시작 (30초마다)
    const startStatusCheck = () => {
      statusCheckTimer.value = setInterval(() => {
        checkVerificationStatus()
      }, 30000) // 30초마다 체크
    }

    // 컴포넌트 언마운트 시 타이머 정리
    onUnmounted(() => {
      if (timer.value) {
        clearTimeout(timer.value)
      }
      if (statusCheckTimer.value) {
        clearInterval(statusCheckTimer.value)
      }
    })

    return {
      step,
      loading,
      errorMessage,
      successMessage,
      hasError,
      showSuccessModal,
      hasSubscriptions,
      subscriptions,
      subscriptionMessage,
      userEmail,
      verificationCodeArray,
      codeInputs,
      timeLeft,
      isCodeComplete,
      goBack,
      closeModal,
      checkSubscriptions,
      requestVerification,
      verifyCode,
      handleInput,
      handleKeydown,
      handlePaste,
      formatTime
    }
  }
}
</script>

<style scoped>
.withdrawal-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.withdrawal-card {
  background: white;
  border-radius: 20px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
  padding: 40px;
  max-width: 600px;
  width: 100%;
}

.header {
  text-align: center;
  margin-bottom: 30px;
}

.header h1 {
  color: #333;
  margin-bottom: 10px;
  font-size: 2.5rem;
}

.header p {
  color: #666;
  font-size: 1.2rem;
}

.step-content {
  margin-bottom: 20px;
}

.warning-box {
  background: #fff3cd;
  border: 1px solid #ffeaa7;
  border-radius: 10px;
  padding: 20px;
  margin-bottom: 30px;
}

.warning-box h3 {
  color: #856404;
  margin-bottom: 15px;
}

.warning-box ul {
  color: #856404;
  margin: 0;
  padding-left: 20px;
}

.warning-box li {
  margin-bottom: 8px;
}

.subscription-warning {
  text-align: center;
  color : black;
}

.subscription-warning h3 {
  color: #dc3545;
  margin-bottom: 15px;
}

.subscription-list {
  background: #f8f9fa;
  border-radius: 10px;
  padding: 20px;
  margin: 20px 0;
  text-align: left;
}

.subscription-list h4 {
  margin-bottom: 15px;
  color: #333;
}

.subscription-item {
  background: white;
  border-radius: 8px;
  padding: 15px;
  margin-bottom: 10px;
  border-left: 4px solid #007bff;
}

.subscription-info {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.product-type {
  font-weight: bold;
  color: #007bff;
}

.product-name {
  font-size: 1.1rem;
  color: #333;
}

.bank-name {
  color: #666;
}

.subscribe-date {
  font-size: 0.9rem;
  color: #999;
}

.verification-request {
  text-align: center;
  color : black;
}

.verification-request h3 {
  color: #28a745;
  margin-bottom: 15px;
}

.button-group {
  display: flex;
  gap: 15px;
  justify-content: center;
  flex-wrap: wrap;
  margin-top: 30px;
}

.btn-primary, .btn-secondary {
  padding: 12px 30px;
  border: none;
  border-radius: 25px;
  font-size: 1rem;
  font-weight: bold;
  cursor: pointer;
  transition: all 0.3s ease;
  min-width: 150px;
}

.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-secondary {
  background: #6c757d;
  color: white;
}

.btn-secondary:hover:not(:disabled) {
  background: #5a6268;
  transform: translateY(-2px);
}

.error-message {
  background: #f8d7da;
  color: #721c24;
  padding: 15px;
  border-radius: 10px;
  margin-top: 20px;
  text-align: center;
}

.success-message {
  background: #d4edda;
  color: #155724;
  padding: 15px;
  border-radius: 10px;
  margin-top: 20px;
  text-align: center;
}

/* 3단계 이메일 인증 스타일 (EmailVerificationView와 동일) */
.verification-card-inner {
  background: linear-gradient(145deg, rgba(17, 24, 39, 0.9), rgba(31, 41, 55, 0.9));
  backdrop-filter: blur(20px);
  border: 1px solid rgba(99, 102, 241, 0.3);
  border-radius: 24px;
  padding: 40px;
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

.verification-title {
  font-size: 2rem;
  font-weight: 700;
  background: linear-gradient(135deg, #6366f1, #a855f7);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: 8px;
}

.verification-subtitle {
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

.error-message-inline {
  background: rgba(239, 68, 68, 0.1);
  color: #ef4444;
  padding: 12px;
  border-radius: 8px;
  text-align: center;
  font-weight: 500;
  margin-bottom: 16px;
  border: 1px solid rgba(239, 68, 68, 0.3);
}

.timer-section {
  text-align: center;
}

.timer-text {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  color: #fbbf24;
  font-weight: 700;
  font-size: 1.1rem;
  margin: 0;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.8);
}

.timer-icon {
  width: 22px;
  height: 22px;
  color: #f59e0b;
  filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.3));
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
  color: #ffffff;
  font-weight: 600;
  margin-bottom: 8px;
}

.resend-btn {
  background: rgba(99, 102, 241, 0.15);
  border: 2px solid #6366f1;
  color: #ffffff;
  font-weight: 700;
  border-radius: 8px;
  padding: 10px 18px;
  font-size: 0.95rem;
  cursor: pointer;
  transition: all 0.3s ease;
  text-shadow: 0 1px 3px rgba(0, 0, 0, 0.7);
}

.resend-btn:hover:not(:disabled) {
  background: rgba(99, 102, 241, 0.25);
  border-color: #8b5cf6;
  color: #ffffff;
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
  text-shadow: 0 1px 3px rgba(0, 0, 0, 0.8);
}

.resend-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  background: rgba(99, 102, 241, 0.08);
  border-color: rgba(99, 102, 241, 0.4);
  color: rgba(255, 255, 255, 0.7);
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.5);
}

.back-section {
  color : black;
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

/* 모달 스타일 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  backdrop-filter: blur(5px);
}

.modal-content {
  background: white;
  border-radius: 20px;
  padding: 40px;
  max-width: 400px;
  width: 90%;
  text-align: center;
  box-shadow: 0 25px 50px rgba(0, 0, 0, 0.3);
  animation: modalSlideIn 0.3s ease-out;
}

@keyframes modalSlideIn {
  from {
    opacity: 0;
    transform: translateY(-30px) scale(0.9);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

.modal-icon {
  margin-bottom: 20px;
}

.success-icon {
  width: 80px;
  height: 80px;
  color: #10b981;
  margin: 0 auto;
}

.modal-title {
  font-size: 1.8rem;
  font-weight: 700;
  color: #333;
  margin-bottom: 15px;
}

.modal-message {
  font-size: 1.2rem;
  color: #666;
  margin-bottom: 8px;
}

.modal-sub-message {
  font-size: 1rem;
  color: #999;
  margin-bottom: 30px;
}

.modal-btn {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 25px;
  padding: 12px 40px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.modal-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);
}

/* 반응형 디자인 */
@media (max-width: 768px) {
  .withdrawal-card {
    padding: 20px;
    margin: 10px;
  }
  
  .header h1 {
    font-size: 2rem;
  }
  
  .button-group {
    flex-direction: column;
    align-items: center;
  }
  
  .btn-primary, .btn-secondary {
    width: 100%;
    max-width: 300px;
  }
  
  .verification-card-inner {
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

  .modal-content {
    padding: 30px 20px;
    max-width: 350px;
  }

  .modal-title {
    font-size: 1.5rem;
  }

  .success-icon {
    width: 60px;
    height: 60px;
  }
}
</style>