<template>
  <div class="google-callback">
    <div class="loading-container">
      <div class="loading-spinner"></div>
      <p>로그인 처리 중...</p>
    </div>
  </div>
</template>

<script>
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'

export default {
  name: 'GoogleCallbackView',
  setup() {
    const router = useRouter()
    const authStore = useAuthStore()

    const handleGoogleCallback = async () => {
      try {
        const response = await fetch('http://localhost:8000/accounts/google/callback/' + window.location.search)
        const data = await response.json()

        if (response.ok && data.user && data.tokens) {
          // 사용자 정보와 토큰 저장
          authStore.setTokens(data.tokens.access, data.tokens.refresh)
          authStore.user = data.user
          
          // 환영 메시지 표시
          alert(data.message)
          
          // 메인 페이지로 리다이렉트
          router.push('/')
        } else {
          throw new Error(data.error || '로그인에 실패했습니다.')
        }
      } catch (error) {
        console.error('Google 로그인 에러:', error)
        alert(error.message || '로그인 처리 중 오류가 발생했습니다.')
        router.push('/login')
      }
    }

    // 컴포넌트가 마운트되면 콜백 처리
    handleGoogleCallback()
  }
}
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