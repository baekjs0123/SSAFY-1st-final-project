<template>
  <div class="login-container">
    <h2>로그인</h2>
    <form v-if="step === 1" @submit.prevent="login">
      <div>
        <label>아이디</label>
        <input v-model="username" required />
      </div>
      <div>
        <label>비밀번호</label>
        <input type="password" v-model="password" required />
      </div>
      <button type="submit" class="login-btn">로그인</button>
      <div class="divider">또는</div>
      <button type="button" @click="googleLogin" class="google-btn">
        구글 계정으로 로그인
      </button>
      <div v-if="error" class="error">{{ error }}</div>
    </form>
    <form v-else @submit.prevent="verifyCode">
      <div>
        <label>이메일로 전송된 6자리 인증 코드</label>
        <input v-model="code" maxlength="6" required />
      </div>
      <button type="submit">인증</button>
      <div v-if="error" class="error">{{ error }}</div>
    </form>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'LoginView',
  data() {
    return {
      username: '',
      password: '',
      code: '',
      step: 1,
      userEmail: '',
      refresh: '',
      error: ''
    };
  },
  methods: {
    async login() {
      this.error = '';
      try {
        const res = await axios.post('/api/accounts/login/', {
          username: this.username,
          password: this.password
        });
        if (res.data.requires_verification) {
          this.step = 2;
          this.userEmail = res.data.user_email;
          this.refresh = res.data.refresh;
        } else {
          localStorage.setItem('access', res.data.access);
          localStorage.setItem('refresh', res.data.refresh);
          this.$router.push('/');
        }
      } catch (e) {
        this.error = e.response?.data?.detail || '로그인 실패';
      }
    },
    googleLogin() {
        const CLIENT_ID = '150576577796-1l7f110rc8g2v88eet6e1hld371el8cn.apps.googleusercontent.com';
        const REDIRECT_URI = encodeURIComponent('http://localhost:5173/google/callback');
        const SCOPE = encodeURIComponent('email profile');
        
        const authUrl = 
            `https://accounts.google.com/o/oauth2/v2/auth?` +
            `client_id=${CLIENT_ID}&` +
            `redirect_uri=${REDIRECT_URI}&` +
            `response_type=code&` +
            `scope=${SCOPE}&` +
            `access_type=offline`;
        
        window.location.href = authUrl;
    }
  }
};
</script>

<style scoped>
.login-container {
  max-width: 400px;
  margin: 40px auto;
  padding: 2em;
  border: 1px solid #eee;
  border-radius: 8px;
  background: #fff;
}

.login-btn, .google-btn {
  width: 100%;
  padding: 12px;
  border-radius: 4px;
  border: none;
  margin: 8px 0;
  cursor: pointer;
  font-size: 1rem;
}

.login-btn {
  background: #222;
  color: white;
}

.google-btn {
  background: #4285F4;
  color: white;
}

.divider {
  text-align: center;
  margin: 20px 0;
  color: #666;
}

.error {
  color: red;
  margin-top: 1em;
}
</style>