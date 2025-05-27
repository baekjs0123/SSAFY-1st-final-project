<template>
  <div class="google-callback">
    <div class="loading-container">
      <div class="loading-spinner"></div>
      <p>로그인 처리 중...</p>
    </div>
  </div>
</template>

<script setup>

import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'
import { showSuccess, showError } from '@/components/NotificationSystem.vue'

const router = useRouter()
const authStore = useAuthStore()

const handleGoogleCallback = async () => {
  try {
    console.log('구글 로그인 콜백 처리 시작')
    const response = await fetch('http://localhost:8000/accounts/google/callback/' + window.location.search)
    const data = await response.json()
    
    console.log('구글 로그인 응답:', data)

    if (response.ok && data.user && data.tokens) {
      // 사용자 정보와 토큰 저장
      authStore.setTokens(data.tokens.access, data.tokens.refresh)
      authStore.user = data.user
      
      console.log('구글 로그인 성공, 사용자 정보:', data.user)
      
      // 환영 메시지 표시
      showSuccess(data.message || '구글 로그인이 완료되었습니다.')
      
      // 바로 메인 페이지로 리다이렉트 (히스토리 대체)
      router.replace('/')
    } else {
      // 에러 메시지 처리
      const errorMessage = data.error || '로그인에 실패했습니다.'
      throw new Error(errorMessage)
    }
  } catch (error) {
    console.error('Google 로그인 에러:', error)
    
    // 에러 메시지에 따라 다른 처리
    const errorMessage = error.message || '로그인 처리 중 오류가 발생했습니다.'
    
    if (errorMessage.includes('이메일이 이미 사용 중입니다')) {
      showError('이 이메일은 이미 일반 회원가입으로 등록된 계정입니다.\n일반 로그인을 이용해주세요.')
    } else {
      showError(errorMessage)
    }
    
    // 에러 시 1초 후 로그인 페이지로 이동 (에러 메시지를 볼 수 있도록)
    setTimeout(() => {
      router.replace('/login')
    }, 1500)
  }
}

// 즉시 콜백 처리 (컴포넌트 마운트 대기 없이)
handleGoogleCallback()
</script>

<style scoped>
.google-callback {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  background-color: #f5f5f5;
}

.loading-container {
  text-align: center;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  margin: 0 auto 20px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #3498db;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

p {
  font-size: 1.2rem;
  color: #333;
  margin: 0;
}
</style> 