<template>
  <div class="change-password-container">
    <div class="change-password-card">
      <div class="card-header">
        <h2 class="title">비밀번호 변경</h2>
        <p class="subtitle">보안을 위해 주기적으로 비밀번호를 변경해주세요</p>
      </div>

      <!-- 구글 로그인 사용자 제한 메시지 -->
      <div v-if="authStore.isGoogleUser" class="google-user-notice">
        <div class="notice-header">
          <div class="google-logo">
            <svg viewBox="0 0 24 24" width="32" height="32">
              <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
              <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
              <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/>
              <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/>
            </svg>
          </div>
          <div class="notice-badge">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" d="M9 12.75L11.25 15 15 9.75m-3.75 5.25a9 9 0 110-18 9 9 0 010 18z" />
            </svg>
            <span>Google 계정</span>
          </div>
        </div>
        
        <div class="notice-content">
          <h3>비밀번호 변경이 제한됩니다</h3>
          <p class="main-description">
            Google 소셜 로그인으로 가입하신 계정은 Google에서 보안을 관리합니다.
          </p>
          <div class="info-box">
            <div class="info-item">
              <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" d="M9 12.75L11.25 15 15 9.75m-3.75 5.25a9 9 0 110-18 9 9 0 010 18z" />
              </svg>
              <span>더 안전한 보안 관리</span>
            </div>
            <div class="info-item">
              <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" d="M15.75 5.25a3 3 0 013 3m3 0a6 6 0 01-7.029 5.912c-.563-.097-1.159.026-1.563.43L10.5 17.25H8.25v2.25H6v2.25H2.25v-2.818c0-.597.237-1.17.659-1.591l6.499-6.499c.404-.404.527-1 .43-1.563A6 6 0 1121.75 8.25z" />
              </svg>
              <span>Google 2단계 인증 지원</span>
            </div>
          </div>
          <p class="help-text">
            비밀번호 변경이 필요한 경우 
            <a href="https://myaccount.google.com/security" target="_blank" class="google-link">
              Google 계정 설정
              <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" d="M13.5 6H5.25A2.25 2.25 0 003 8.25v10.5A2.25 2.25 0 005.25 21h10.5A2.25 2.25 0 0018 18.75V10.5m-10.5 6L21 3m0 0h-5.25M21 3v5.25" />
              </svg>
            </a>
            에서 변경해주세요.
          </p>
        </div>
        
        <div class="notice-actions">
          <button type="button" @click="goBack" class="back-btn">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" d="M10.5 19.5L3 12m0 0l7.5-7.5M3 12h18" />
            </svg>
            돌아가기
          </button>
        </div>
      </div>
      
      <form v-if="!authStore.isGoogleUser" @submit.prevent="handleChangePassword" class="change-password-form">
        <div class="form-group">
          <label for="old_password">현재 비밀번호</label>
          <div class="input-wrapper">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor" class="input-icon">
              <path stroke-linecap="round" stroke-linejoin="round" d="M16.5 10.5V6.75a4.5 4.5 0 10-9 0v3.75m-.75 11.25h10.5a2.25 2.25 0 002.25-2.25v-6.75a2.25 2.25 0 00-2.25-2.25H6.75a2.25 2.25 0 00-2.25 2.25v6.75a2.25 2.25 0 002.25 2.25z" />
            </svg>
            <input
              id="old_password"
              v-model="formData.old_password"
              type="password"
              required
              placeholder="현재 비밀번호를 입력하세요"
              :disabled="authStore.isLoading"
            />
          </div>
        </div>

        <div class="form-group">
          <label for="new_password">새 비밀번호</label>
          <div class="input-wrapper">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor" class="input-icon">
              <path stroke-linecap="round" stroke-linejoin="round" d="M15.75 5.25a3 3 0 013 3m3 0a6 6 0 01-7.029 5.912c-.563-.097-1.159.026-1.563.43L10.5 17.25H8.25v2.25H6v2.25H2.25v-2.818c0-.597.237-1.17.659-1.591l6.499-6.499c.404-.404.527-1 .43-1.563A6 6 0 1121.75 8.25z" />
            </svg>
            <input
              id="new_password"
              v-model="formData.new_password"
              type="password"
              required
              placeholder="새 비밀번호를 입력하세요"
              :disabled="authStore.isLoading"
            />
          </div>
        </div>

        <div class="form-group">
          <label for="new_password_confirm">새 비밀번호 확인</label>
          <div class="input-wrapper">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor" class="input-icon">
              <path stroke-linecap="round" stroke-linejoin="round" d="M9 12.75L11.25 15 15 9.75M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <input
              id="new_password_confirm"
              v-model="formData.new_password_confirm"
              type="password"
              required
              placeholder="새 비밀번호를 다시 입력하세요"
              :disabled="authStore.isLoading"
            />
          </div>
        </div>

        <div v-if="errorMessage" class="error-message">
          {{ errorMessage }}
        </div>

        <div v-if="successMessage" class="success-message">
          {{ successMessage }}
        </div>

        <div v-if="errors && Object.keys(errors).length > 0" class="error-list">
          <ul>
            <li v-for="(errorList, field) in errors" :key="field">
              <span v-for="error in errorList" :key="error">{{ error }}</span>
            </li>
          </ul>
        </div>

        <div class="button-group">
          <button type="button" @click="goBack" class="cancel-btn" :disabled="authStore.isLoading">
            취소
          </button>
          <button type="submit" class="change-password-btn" :disabled="authStore.isLoading">
            <span v-if="authStore.isLoading" class="loading-spinner"></span>
            {{ authStore.isLoading ? '변경 중...' : '비밀번호 변경' }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/authStore'

const router = useRouter()
const authStore = useAuthStore()

const formData = reactive({
  old_password: '',
  new_password: '',
  new_password_confirm: ''
})

const errorMessage = ref('')
const successMessage = ref('')
const errors = ref({})

const handleChangePassword = async () => {
  errorMessage.value = ''
  successMessage.value = ''
  errors.value = {}
  
  if (formData.new_password !== formData.new_password_confirm) {
    errorMessage.value = '새 비밀번호가 일치하지 않습니다.'
    return
  }
  
  const result = await authStore.changePassword(formData)
  
  if (result.success) {
    successMessage.value = result.message
    // 폼 초기화
    Object.assign(formData, {
      old_password: '',
      new_password: '',
      new_password_confirm: ''
    })
    
    // 3초 후 프로필 페이지로 이동
    setTimeout(() => {
      router.push('/profile')
    }, 3000)
  } else {
    errorMessage.value = result.message
    errors.value = result.errors
  }
}

const goBack = () => {
  router.go(-1)
}
</script>

<style scoped>
.change-password-container {
  min-height: calc(100vh - 70px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.change-password-card {
  background: linear-gradient(145deg, rgba(17, 24, 39, 0.8), rgba(31, 41, 55, 0.8));
  backdrop-filter: blur(20px);
  border: 1px solid rgba(99, 102, 241, 0.2);
  border-radius: 24px;
  padding: 40px;
  width: 100%;
  max-width: 450px;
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

.google-user-notice {
  background: linear-gradient(135deg, rgba(66, 133, 244, 0.08), rgba(52, 168, 83, 0.08));
  border: 1px solid rgba(66, 133, 244, 0.2);
  border-radius: 20px;
  padding: 0;
  margin-bottom: 24px;
  overflow: hidden;
  position: relative;
}

.google-user-notice::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, #4285F4, #34A853, #FBBC05, #EA4335);
}

.notice-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 24px 28px 16px;
  background: rgba(255, 255, 255, 0.02);
}

.google-logo {
  display: flex;
  align-items: center;
  gap: 12px;
}

.google-logo svg {
  filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.1));
}

.notice-badge {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  background: rgba(66, 133, 244, 0.15);
  border: 1px solid rgba(66, 133, 244, 0.3);
  border-radius: 20px;
  font-size: 0.85rem;
  font-weight: 600;
  color: #4285F4;
}

.notice-badge svg {
  width: 16px;
  height: 16px;
}

.notice-content {
  padding: 0 28px 24px;
}

.notice-content h3 {
  margin: 0 0 16px 0;
  font-size: 1.4rem;
  font-weight: 700;
  color: var(--text-primary);
  background: linear-gradient(135deg, #4285F4, #34A853);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.main-description {
  margin: 0 0 20px 0;
  font-size: 1rem;
  color: var(--text-secondary);
  line-height: 1.6;
}

.info-box {
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 20px;
  margin: 20px 0;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
  font-size: 0.9rem;
  color: var(--text-secondary);
}

.info-item:last-child {
  margin-bottom: 0;
}

.info-item svg {
  width: 18px;
  height: 18px;
  color: #34A853;
  flex-shrink: 0;
}

.help-text {
  margin: 20px 0 0 0;
  font-size: 0.9rem;
  color: var(--text-secondary);
  line-height: 1.6;
}

.google-link {
  color: #4285F4;
  text-decoration: none;
  font-weight: 600;
  display: inline-flex;
  align-items: center;
  gap: 4px;
  transition: all 0.2s ease;
}

.google-link:hover {
  color: #3367D6;
  text-decoration: underline;
}

.google-link svg {
  width: 14px;
  height: 14px;
}

.notice-actions {
  padding: 0 28px 28px;
}

.back-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  width: 100%;
  padding: 14px 24px;
  background: linear-gradient(135deg, rgba(75, 85, 99, 0.8), rgba(55, 65, 81, 0.8));
  color: var(--text-primary);
  border: 1px solid rgba(75, 85, 99, 0.5);
  border-radius: 12px;
  font-weight: 600;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.3s ease;
}

.back-btn:hover {
  background: linear-gradient(135deg, rgba(75, 85, 99, 1), rgba(55, 65, 81, 1));
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.2);
}

.back-btn svg {
  width: 18px;
  height: 18px;
}

.change-password-form {
  display: flex;
  flex-direction: column;
  gap: 24px;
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

.error-message {
  color: #ef4444;
  font-size: 0.875rem;
  text-align: center;
  padding: 8px;
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.2);
  border-radius: 8px;
}

.success-message {
  color: #10b981;
  font-size: 0.875rem;
  text-align: center;
  padding: 8px;
  background: rgba(16, 185, 129, 0.1);
  border: 1px solid rgba(16, 185, 129, 0.2);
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

.button-group {
  display: flex;
  gap: 12px;
  margin-top: 8px;
}

.cancel-btn {
  flex: 1;
  padding: 14px;
  background: rgba(75, 85, 99, 0.6);
  color: var(--text-primary);
  border: 1px solid rgba(75, 85, 99, 0.5);
  border-radius: 12px;
  font-weight: 600;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.3s ease;
}

.cancel-btn:hover:not(:disabled) {
  background: rgba(75, 85, 99, 0.8);
  transform: translateY(-2px);
}

.change-password-btn {
  flex: 2;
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
}

.change-password-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 10px 25px rgba(99, 102, 241, 0.3);
}

.change-password-btn:disabled,
.cancel-btn:disabled {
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

@media (max-width: 640px) {
  .change-password-card {
    padding: 24px;
    margin: 20px;
  }
  
  .title {
    font-size: 1.75rem;
  }
  
  .button-group {
    flex-direction: column;
  }

  .notice-header {
    padding: 20px 20px 12px;
    flex-direction: column;
    gap: 16px;
    align-items: flex-start;
  }

  .notice-badge {
    align-self: flex-end;
  }

  .notice-content {
    padding: 0 20px 20px;
  }

  .notice-content h3 {
    font-size: 1.2rem;
  }

  .info-box {
    padding: 16px;
  }

  .notice-actions {
    padding: 0 20px 20px;
  }
}
</style> 