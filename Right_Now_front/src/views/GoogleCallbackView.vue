<template>
  <div class="google-callback">
    <div class="loading-container">
      <div class="loading-spinner"></div>
      <p>로그인 처리 중...</p>
      <p class="note">잠시만 기다려주세요. 구글 로그인을 처리하고 있습니다.</p>
    </div>
  </div>
</template>

<script>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'

export default {
  name: 'GoogleCallbackView',
  setup() {
    const router = useRouter()
    const authStore = useAuthStore()

    onMounted(() => {
      // Django 백엔드에서 이미 처리되므로 여기서는 단순히 대기
      // localStorage에서 토큰 확인하여 로그인 상태 업데이트
      const checkLoginStatus = () => {
        const accessToken = localStorage.getItem('access_token')
        const userStr = localStorage.getItem('user')
        
        if (accessToken && userStr) {
          try {
            const user = JSON.parse(userStr)
            authStore.setTokens(accessToken, localStorage.getItem('refresh_token'))
            authStore.user = user
            router.push('/')
          } catch (error) {
            console.error('사용자 정보 파싱 오류:', error)
            router.push('/login')
          }
        } else {
          // 토큰이 없으면 일정 시간 후 다시 확인 (Django 처리 대기)
          setTimeout(checkLoginStatus, 1000)
        }
      }
      
      // 1초 후 체크 시작
      setTimeout(checkLoginStatus, 1000)
    })

    return {}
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
  padding: 2rem;
  background: white;
  border-radius: 10px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.loading-spinner {
  width: 50px;
  height: 50px;
  margin: 0 auto 20px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #4285f4;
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
  margin: 10px 0;
}

.note {
  font-size: 0.9rem;
  color: #666;
  margin-top: 1rem;
}
</style> 