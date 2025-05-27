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

      <!-- 3단계: 이메일 인증 -->
      <div v-if="step === 3" class="step-content">
        <div class="verification-section">
          <h3>📧 이메일 인증</h3>
          <p>{{ userEmail }}로 인증 코드를 발송했습니다.</p>
          <p>이메일에서 6자리 인증 코드를 확인하고 입력해주세요.</p>

          <div class="verification-input">
            <input
              v-model="verificationCode"
              type="text"
              placeholder="인증 코드 6자리"
              maxlength="6"
              @input="formatVerificationCode"
              @keyup.enter="verifyCode"
            />
          </div>

          <div class="timer" v-if="timeLeft > 0">
            인증 코드 유효시간: {{ Math.floor(timeLeft / 60) }}:{{ String(timeLeft % 60).padStart(2, '0') }}
          </div>

          <div class="button-group">
            <button @click="verifyCode" class="btn-primary" :disabled="loading || !verificationCode || verificationCode.length !== 6">
              <span v-if="loading">인증 중...</span>
              <span v-else>회원탈퇴 완료</span>
            </button>
            <button @click="requestVerification" class="btn-secondary" :disabled="loading">
              인증 코드 재발송
            </button>
            <button @click="goBack" class="btn-cancel">취소</button>
          </div>
        </div>
      </div>

      <!-- 에러 메시지 -->
      <div v-if="errorMessage" class="error-message">
        {{ errorMessage }}
      </div>

      <!-- 성공 메시지 -->
      <div v-if="successMessage" class="success-message">
        {{ successMessage }}
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, onUnmounted } from 'vue'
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
    
    // 가입 상품 관련
    const hasSubscriptions = ref(false)
    const subscriptions = ref([])
    const subscriptionMessage = ref('')
    
    // 이메일 인증 관련
    const userEmail = ref('')
    const verificationCode = ref('')
    const timeLeft = ref(300) // 5분
    const timer = ref(null)
    const statusCheckTimer = ref(null)

    const API_URL = 'http://127.0.0.1:8000'

    // 뒤로가기
    const goBack = () => {
      router.push('/profile')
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
      if (!verificationCode.value || verificationCode.value.length !== 6) {
        errorMessage.value = '6자리 인증 코드를 입력해주세요.'
        return
      }

      loading.value = true
      errorMessage.value = ''

      try {
        const response = await axios.post(`${API_URL}/accounts/withdrawal/verify/`, {
          verification_code: verificationCode.value
        }, {
          headers: {
            Authorization: `Bearer ${authStore.accessToken}`
          }
        })

        successMessage.value = response.data.message
        
        // 로그아웃 처리
        authStore.logout()
        
        // 3초 후 홈페이지로 이동
        setTimeout(() => {
          router.push('/')
        }, 3000)

      } catch (error) {
        console.error('회원탈퇴 실패:', error)
        errorMessage.value = error.response?.data?.error || '회원탈퇴 처리 중 오류가 발생했습니다.'
      } finally {
        loading.value = false
      }
    }

    // 인증 코드 포맷팅
    const formatVerificationCode = () => {
      verificationCode.value = verificationCode.value.replace(/\D/g, '')
    }

    // 타이머 시작
    const startTimer = () => {
      timeLeft.value = 300
      timer.value = setInterval(() => {
        timeLeft.value--
        if (timeLeft.value <= 0) {
          clearInterval(timer.value)
          checkVerificationStatus() // 만료 시 서버에서 상태 확인
        }
      }, 1000)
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
          // 만료된 경우 1단계로 돌아가기
          step.value = 1
          clearInterval(timer.value)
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
        clearInterval(timer.value)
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
      hasSubscriptions,
      subscriptions,
      subscriptionMessage,
      userEmail,
      verificationCode,
      timeLeft,
      goBack,
      checkSubscriptions,
      requestVerification,
      verifyCode,
      formatVerificationCode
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
}

.verification-request h3 {
  color: #28a745;
  margin-bottom: 15px;
}

.verification-section {
  text-align: center;
}

.verification-section h3 {
  color: #007bff;
  margin-bottom: 15px;
}

.verification-input {
  margin: 20px 0;
}

.verification-input input {
  width: 200px;
  padding: 15px;
  font-size: 1.5rem;
  text-align: center;
  border: 2px solid #ddd;
  border-radius: 10px;
  letter-spacing: 5px;
}

.verification-input input:focus {
  outline: none;
  border-color: #007bff;
}

.timer {
  color: #dc3545;
  font-weight: bold;
  margin: 10px 0;
}

.button-group {
  display: flex;
  gap: 15px;
  justify-content: center;
  flex-wrap: wrap;
  margin-top: 30px;
}

.btn-primary, .btn-secondary, .btn-cancel {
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

.btn-cancel {
  background: #dc3545;
  color: white;
}

.btn-cancel:hover {
  background: #c82333;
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
  
  .btn-primary, .btn-secondary, .btn-cancel {
    width: 100%;
    max-width: 300px;
  }
}
</style> 