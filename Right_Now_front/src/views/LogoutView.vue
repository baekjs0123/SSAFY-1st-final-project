<template>
  <div class="logout-container">
    <h2>로그아웃</h2>
    <button @click="logout">로그아웃</button>
    <div v-if="message">{{ message }}</div>
    <div v-if="error" class="error">{{ error }}</div>
  </div>
</template>

<script>
import axios from 'axios';
export default {
  name: 'LogoutView',
  data() {
    return {
      message: '',
      error: ''
    };
  },
  methods: {
    async logout() {
      this.error = '';
      try {
        const refresh = localStorage.getItem('refresh');
        if (!refresh) {
          this.error = '로그인 정보가 없습니다.';
          return;
        }
        await axios.post('/api/accounts/logout/', { refresh });
        localStorage.removeItem('access');
        localStorage.removeItem('refresh');
        this.message = '성공적으로 로그아웃되었습니다.';
        this.$router.push('/');
      } catch (e) {
        this.error = e.response?.data?.error || '로그아웃 실패';
      }
    }
  }
};
</script>

<style scoped>
.logout-container { max-width: 400px; margin: 40px auto; padding: 2em; border: 1px solid #eee; border-radius: 8px; background: #fff; }
.error { color: red; margin-top: 1em; }
</style>
