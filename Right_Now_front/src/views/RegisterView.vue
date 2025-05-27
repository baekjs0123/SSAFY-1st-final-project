<template>
  <div class="register-container">
    <div class="register-card">
      <div class="card-header">
        <h2 class="title">회원가입</h2>
        <p class="subtitle">Right Now와 함께 시작하세요</p>
      </div>
      
      <form @submit.prevent="handleRegister" class="register-form">
        <div class="form-group">
          <label for="username">아이디 *</label>
          <div class="input-with-button">
            <div class="input-wrapper">
              <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor" class="input-icon">
                <path stroke-linecap="round" stroke-linejoin="round" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
              </svg>
              <input
                id="username"
                v-model="formData.username"
                type="text"
                required
                placeholder="아이디를 입력하세요 (@ 기호 사용 불가)"
                :disabled="authStore.isLoading"
                @input="handleUsernameInput"
                @keypress="preventAtSymbol"
              />
            </div>
            <button 
              type="button" 
              @click="checkUsernameDuplicate" 
              class="check-btn"
              :disabled="!formData.username || isCheckingUsername"
            >
              {{ isCheckingUsername ? '확인 중...' : '중복 확인' }}
            </button>
          </div>
          <div v-if="usernameCheckMessage" :class="['check-message', usernameCheckResult ? 'success' : 'error']">
            {{ usernameCheckMessage }}
          </div>
        </div>

        <div class="form-group">
          <label for="email">이메일 *</label>
          <div class="input-with-button">
            <div class="input-wrapper">
              <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor" class="input-icon">
                <path stroke-linecap="round" stroke-linejoin="round" d="M21.75 6.75v10.5a2.25 2.25 0 01-2.25 2.25h-15a2.25 2.25 0 01-2.25-2.25V6.75m19.5 0A2.25 2.25 0 0019.5 4.5h-15a2.25 2.25 0 00-2.25 2.25m19.5 0v.243a2.25 2.25 0 01-1.07 1.916l-7.5 4.615a2.25 2.25 0 01-2.36 0L3.32 8.91a2.25 2.25 0 01-1.07-1.916V6.75" />
              </svg>
              <input
                id="email"
                v-model="formData.email"
                type="email"
                required
                placeholder="이메일을 입력하세요"
                :disabled="authStore.isLoading"
                @input="resetEmailCheck"
              />
            </div>
            <button 
              type="button" 
              @click="checkEmailDuplicate" 
              class="check-btn"
              :disabled="!formData.email || isCheckingEmail"
            >
              {{ isCheckingEmail ? '확인 중...' : '중복 확인' }}
            </button>
          </div>
          <div v-if="emailCheckMessage" :class="['check-message', emailCheckResult ? 'success' : 'error']">
            {{ emailCheckMessage }}
          </div>
        </div>

        <div class="form-group">
          <label for="password">비밀번호 *</label>
          <div class="input-wrapper">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor" class="input-icon">
              <path stroke-linecap="round" stroke-linejoin="round" d="M16.5 10.5V6.75a4.5 4.5 0 10-9 0v3.75m-.75 11.25h10.5a2.25 2.25 0 002.25-2.25v-6.75a2.25 2.25 0 00-2.25-2.25H6.75a2.25 2.25 0 00-2.25 2.25v6.75a2.25 2.25 0 002.25 2.25z" />
            </svg>
            <input
              id="password"
              v-model="formData.password"
              type="password"
              required
              placeholder="비밀번호를 입력하세요"
              :disabled="authStore.isLoading"
            />
          </div>
        </div>

        <div class="form-group">
          <label for="password_confirm">비밀번호 확인 *</label>
          <div class="input-wrapper">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor" class="input-icon">
              <path stroke-linecap="round" stroke-linejoin="round" d="M9 12.75L11.25 15 15 9.75M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <input
              id="password_confirm"
              v-model="formData.password_confirm"
              type="password"
              required
              placeholder="비밀번호를 다시 입력하세요"
              :disabled="authStore.isLoading"
            />
          </div>
        </div>

        <div class="form-group">
          <label for="age">나이</label>
          <div class="input-wrapper">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor" class="input-icon">
              <path stroke-linecap="round" stroke-linejoin="round" d="M6.75 3v2.25M17.25 3v2.25M3 18.75V7.5a2.25 2.25 0 012.25-2.25h13.5A2.25 2.25 0 0121 7.5v11.25m-18 0A2.25 2.25 0 005.25 21h13.5a2.25 2.25 0 002.25-2.25m-18 0v-7.5A2.25 2.25 0 015.25 9h13.5a2.25 2.25 0 012.25 2.25v7.5" />
            </svg>
            <input
              id="age"
              v-model.number="formData.age"
              type="number"
              min="18"
              max="100"
              placeholder="나이를 입력하세요"
              :disabled="authStore.isLoading"
            />
          </div>
        </div>

        <div class="form-group">
          <label for="current_assets">현재 자산</label>
          <div class="input-wrapper">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor" class="input-icon">
              <path stroke-linecap="round" stroke-linejoin="round" d="M12 6v12m-3-2.818l.879.659c1.171.879 3.07.879 4.242 0 1.172-.879 1.172-2.303 0-3.182C13.536 12.219 12.768 12 12 12c-.725 0-1.45-.22-2.003-.659-1.106-.879-1.106-2.303 0-3.182s2.9-.879 4.006 0l.415.33M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <input
              id="current_assets"
              v-model="formData.current_assets"
              type="number"
              placeholder="현재 자산을 입력하세요 (원)"
              :disabled="authStore.isLoading"
            />
          </div>
        </div>

        <div class="form-group">
          <label for="salary">연봉</label>
          <div class="input-wrapper">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor" class="input-icon">
              <path stroke-linecap="round" stroke-linejoin="round" d="M20.25 6.375c0 2.278-3.694 4.125-8.25 4.125S3.75 8.653 3.75 6.375m16.5 0c0-2.278-3.694-4.125-8.25-4.125S3.75 4.097 3.75 6.375m16.5 0v11.25c0 2.278-3.694 4.125-8.25 4.125s-8.25-1.847-8.25-4.125V6.375m16.5 0v3.75m-16.5-3.75v3.75m16.5 0v3.75C20.25 16.153 16.556 18 12 18s-8.25-1.847-8.25-4.125v-3.75m16.5 0c0 2.278-3.694 4.125-8.25 4.125s-8.25-1.847-8.25-4.125" />
            </svg>
            <input
              id="salary"
              v-model="formData.salary"
              type="number"
              placeholder="연봉을 입력하세요 (원)"
              :disabled="authStore.isLoading"
            />
          </div>
        </div>

        <div v-if="errorMessage" class="error-message">
          {{ errorMessage }}
        </div>

        <div v-if="errors && Object.keys(errors).length > 0" class="error-list">
          <ul>
            <li v-for="(errorList, field) in errors" :key="field">
              <span v-for="error in errorList" :key="error">{{ error }}</span>
            </li>
          </ul>
        </div>

        <button type="submit" class="register-btn" :disabled="authStore.isLoading">
          <span v-if="authStore.isLoading" class="loading-spinner"></span>
          {{ authStore.isLoading ? '가입 중...' : '회원가입' }}
        </button>

        <div class="divider">
          <span>또는</span>
        </div>

        <button type="button" @click="handleGoogleLogin" class="google-login-btn">
          <img src="https://www.google.com/favicon.ico" alt="Google" class="google-icon">
          Google로 계속하기
        </button>
      </form>

      <div class="form-footer">
        <p>이미 계정이 있으신가요? <router-link to="/login" class="link">로그인</router-link></p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/authStore'
import axios from 'axios'

const router = useRouter()
const authStore = useAuthStore()

const formData = reactive({
  username: '',
  email: '',
  password: '',
  password_confirm: '',
  age: null,
  current_assets: null,
  salary: null
})

const errorMessage = ref('')
const errors = ref({})

// 중복 체크 관련 상태
const isCheckingUsername = ref(false)
const usernameCheckMessage = ref('')
const usernameCheckResult = ref(null) // true: 사용 가능, false: 중복, null: 미확인

const isCheckingEmail = ref(false)
const emailCheckMessage = ref('')
const emailCheckResult = ref(null) // true: 사용 가능, false: 중복, null: 미확인

const handleRegister = async () => {
  errorMessage.value = ''
  errors.value = {}
  
  // 비밀번호 확인
  if (formData.password !== formData.password_confirm) {
    errorMessage.value = '비밀번호가 일치하지 않습니다.'
    return
  }

  // 필수 필드 검증
  if (!formData.username || !formData.email || !formData.password) {
    errorMessage.value = '사용자명, 이메일, 비밀번호는 필수 입력 항목입니다.'
    return
  }

  // 아이디 @ 기호 검증
  if (formData.username.includes('@')) {
    errorMessage.value = '아이디에는 @ 기호를 사용할 수 없습니다.'
    return
  }

  // 중복 체크 확인
  if (usernameCheckResult.value !== true) {
    errorMessage.value = '아이디 중복 확인을 완료해주세요.'
    return
  }

  if (emailCheckResult.value !== true) {
    errorMessage.value = '이메일 중복 확인을 완료해주세요.'
    return
  }

  // 이메일 형식 검증
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  if (!emailRegex.test(formData.email)) {
    errorMessage.value = '올바른 이메일 형식이 아닙니다.'
    return
  }

  // 비밀번호 복잡도 검증
  if (formData.password.length < 8) {
    errorMessage.value = '비밀번호는 최소 8자 이상이어야 합니다.'
    return
  }

  // 회원가입 요청 데이터 준비
  const registerData = {
    username: formData.username,
    email: formData.email,
    password: formData.password,
    age: formData.age || null,
    current_assets: formData.current_assets || null,
    salary: formData.salary || null
  }
  
  const result = await authStore.register(registerData)
  
  if (result.success) {
    router.push('/')
  } else {
    errorMessage.value = result.message
    errors.value = result.errors || {}
  }
}

const handleGoogleLogin = async () => {
  try {
    const response = await axios.get('http://localhost:8000/accounts/google/login/')
    window.location.href = response.data.auth_url
  } catch (error) {
    errorMessage.value = 'Google 로그인 중 오류가 발생했습니다.'
    console.error('Google login failed:', error)
  }
}

// 아이디 중복 체크
const checkUsernameDuplicate = async () => {
  if (!formData.username) return
  
  // @ 기호 포함 여부 체크
  if (formData.username.includes('@')) {
    usernameCheckResult.value = false
    usernameCheckMessage.value = '아이디에는 @ 기호를 사용할 수 없습니다.'
    return
  }
  
  isCheckingUsername.value = true
  usernameCheckMessage.value = ''
  
  try {
    const response = await axios.post('http://localhost:8000/accounts/check-username/', {
      username: formData.username
    })
    
    usernameCheckResult.value = response.data.available
    usernameCheckMessage.value = response.data.message
  } catch (error) {
    usernameCheckResult.value = false
    usernameCheckMessage.value = error.response?.data?.error || '중복 확인 중 오류가 발생했습니다.'
  } finally {
    isCheckingUsername.value = false
  }
}

// 이메일 중복 체크
const checkEmailDuplicate = async () => {
  if (!formData.email) return
  
  // 이메일 형식 검증
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  if (!emailRegex.test(formData.email)) {
    emailCheckResult.value = false
    emailCheckMessage.value = '올바른 이메일 형식이 아닙니다.'
    return
  }
  
  isCheckingEmail.value = true
  emailCheckMessage.value = ''
  
  try {
    const response = await axios.post('http://localhost:8000/accounts/check-email/', {
      email: formData.email
    })
    
    emailCheckResult.value = response.data.available
    emailCheckMessage.value = response.data.message
  } catch (error) {
    emailCheckResult.value = false
    emailCheckMessage.value = error.response?.data?.error || '중복 확인 중 오류가 발생했습니다.'
  } finally {
    isCheckingEmail.value = false
  }
}

// @ 기호 입력 방지
const preventAtSymbol = (event) => {
  if (event.key === '@') {
    event.preventDefault()
    // 사용자에게 알림 메시지 표시
    usernameCheckMessage.value = '아이디에는 @ 기호를 사용할 수 없습니다.'
    usernameCheckResult.value = false
    
    // 3초 후 메시지 제거
    setTimeout(() => {
      if (usernameCheckMessage.value === '아이디에는 @ 기호를 사용할 수 없습니다.') {
        usernameCheckMessage.value = ''
        usernameCheckResult.value = null
      }
    }, 3000)
  }
}

// 아이디 입력 처리 (붙여넣기로 @ 기호가 들어오는 경우도 처리)
const handleUsernameInput = (event) => {
  const value = event.target.value
  
  // @ 기호가 포함된 경우 제거
  if (value.includes('@')) {
    formData.username = value.replace(/@/g, '')
    usernameCheckMessage.value = '아이디에는 @ 기호를 사용할 수 없습니다.'
    usernameCheckResult.value = false
    
    // 3초 후 메시지 제거
    setTimeout(() => {
      if (usernameCheckMessage.value === '아이디에는 @ 기호를 사용할 수 없습니다.') {
        usernameCheckMessage.value = ''
        usernameCheckResult.value = null
      }
    }, 3000)
  } else {
    // 정상적인 입력인 경우 중복 체크 상태 초기화
    resetUsernameCheck()
  }
}

// 아이디 입력 시 중복 체크 상태 초기화
const resetUsernameCheck = () => {
  usernameCheckMessage.value = ''
  usernameCheckResult.value = null
}

// 이메일 입력 시 중복 체크 상태 초기화
const resetEmailCheck = () => {
  emailCheckMessage.value = ''
  emailCheckResult.value = null
}
</script>

<style scoped>
.register-container {
  min-height: calc(100vh - 70px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.register-card {
  background: linear-gradient(145deg, rgba(17, 24, 39, 0.8), rgba(31, 41, 55, 0.8));
  backdrop-filter: blur(20px);
  border: 1px solid rgba(99, 102, 241, 0.2);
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
  font-size: 0.95rem;
}

.register-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-group label {
  font-weight: 500;
  color: var(--text-primary);
  font-size: 0.9rem;
}

.input-wrapper {
  position: relative;
  display: flex;
  align-items: center;
}

.input-icon {
  position: absolute;
  left: 12px;
  width: 20px;
  height: 20px;
  color: var(--text-secondary);
  z-index: 1;
}

.input-wrapper input {
  width: 100%;
  padding: 12px 12px 12px 44px;
  border: 1px solid rgba(75, 85, 99, 0.5);
  border-radius: 12px;
  background: rgba(17, 24, 39, 0.6);
  color: var(--text-primary);
  font-size: 0.95rem;
  transition: all 0.3s ease;
}

.input-wrapper input:focus {
  outline: none;
  border-color: var(--primary);
  box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
}

.input-wrapper input:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.input-with-button {
  display: flex;
  gap: 8px;
  align-items: flex-start;
}

.input-with-button .input-wrapper {
  flex: 1;
}

.check-btn {
  padding: 12px 16px;
  background: linear-gradient(135deg, #10b981, #059669);
  color: white;
  border: none;
  border-radius: 12px;
  font-weight: 500;
  font-size: 0.875rem;
  cursor: pointer;
  transition: all 0.3s ease;
  white-space: nowrap;
  min-width: 100px;
}

.check-btn:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
}

.check-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}

.check-message {
  font-size: 0.875rem;
  margin-top: 4px;
  padding: 6px 8px;
  border-radius: 6px;
  font-weight: 500;
}

.check-message.success {
  color: #10b981;
  background: rgba(16, 185, 129, 0.1);
  border: 1px solid rgba(16, 185, 129, 0.2);
}

.check-message.error {
  color: #ef4444;
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.2);
}

.error-message {
  color: #ef4444;
  font-size: 0.875rem;
  text-align: center;
  padding: 8px;
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.2);
  border-radius: 8px;
}

.error-list {
  color: #ef4444;
  font-size: 0.875rem;
  padding: 12px;
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.2);
  border-radius: 8px;
}

.error-list ul {
  margin: 0;
  padding: 0;
  list-style: none;
}

.error-list li {
  margin-bottom: 4px;
}

.register-btn {
  width: 100%;
  padding: 14px;
  background: linear-gradient(135deg, var(--primary), var(--accent));
  color: white;
  border: none;
  border-radius: 12px;
  font-weight: 600;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  margin-top: 8px;
}

.register-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 10px 25px rgba(99, 102, 241, 0.3);
}

.register-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
  transform: none;
}

.loading-spinner {
  width: 20px;
  height: 20px;
  border: 2px solid transparent;
  border-top: 2px solid white;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.form-footer {
  text-align: center;
  margin-top: 24px;
  padding-top: 24px;
  border-top: 1px solid rgba(75, 85, 99, 0.3);
}

.form-footer p {
  color: var(--text-secondary);
  font-size: 0.9rem;
}

.link {
  color: var(--primary);
  text-decoration: none;
  font-weight: 500;
  transition: color 0.3s ease;
}

.link:hover {
  color: var(--primary-dark);
}

.divider {
  display: flex;
  align-items: center;
  text-align: center;
  margin: 20px 0;
}

.divider::before,
.divider::after {
  content: '';
  flex: 1;
  border-bottom: 1px solid rgba(75, 85, 99, 0.3);
}

.divider span {
  padding: 0 10px;
  color: var(--text-secondary);
  font-size: 0.9rem;
}

.google-login-btn {
  width: 100%;
  padding: 12px;
  background: white;
  color: #333;
  border: 1px solid rgba(75, 85, 99, 0.3);
  border-radius: 12px;
  font-weight: 600;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
}

.google-login-btn:hover {
  background: #f8f9fa;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.google-icon {
  width: 20px;
  height: 20px;
}

@media (max-width: 640px) {
  .register-card {
    padding: 24px;
    margin: 20px;
  }
  
  .title {
    font-size: 1.75rem;
  }
  
  .register-form {
    gap: 16px;
  }
}
</style> 