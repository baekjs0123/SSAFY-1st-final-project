<template>
  <div class="change-password-container">
    <div class="change-password-card">
      <div class="card-header">
        <h2 class="title">비밀번호 변경</h2>
        <p class="subtitle">보안을 위해 주기적으로 비밀번호를 변경해주세요</p>
      </div>

      
      <form @submit.prevent="handleChangePassword" class="change-password-form">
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
import { ref, reactive, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/authStore'

const router = useRouter()
const authStore = useAuthStore()

// Google 로그인 사용자인지 확인 (username이 email과 같으면 Google 사용자)
const isGoogleUser = computed(() => {
  return authStore.user && authStore.user.username === authStore.user.email
})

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
  
  // Google 로그인 사용자 체크
  if (isGoogleUser.value) {
    errorMessage.value = '구글 로그인시 비밀번호 변경이 불가능합니다.'
    return
  }
  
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
}
</style> 