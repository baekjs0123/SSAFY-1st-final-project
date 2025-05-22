<template>
  <div class="google-callback-container">
    <div v-if="loading">로그인 처리 중...</div>
    <div v-if="error" class="error">{{ error }}</div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'GoogleAuthCallbackView',
  data() {
    return {
      loading: true,
      error: null
    }
  },
  async mounted() {
    try {
      const code = new URLSearchParams(window.location.search).get('code')
      if (!code) {
        this.error = '인증 코드를 받지 못했습니다.'
        return
      }

      const response = await axios.post('/api/accounts/google/callback/', {
        code,
        redirect_uri: 'http://localhost:5173/google/callback'
      })

      if (response.data.access) {
        localStorage.setItem('access', response.data.access)
        localStorage.setItem('refresh', response.data.refresh)
        this.$router.push('/')
      }
    } catch (error) {
      console.error('Google login error:', error)
      this.error = error.response?.data?.error || '구글 로그인 처리 중 오류가 발생했습니다.'
    } finally {
      this.loading = false
    }
  }
}
</script>

<style scoped>
.google-callback-container {
  max-width: 400px;
  margin: 40px auto;
  padding: 2em;
  text-align: center;
}
.error {
  color: red;
  margin-top: 1em;
}
</style>