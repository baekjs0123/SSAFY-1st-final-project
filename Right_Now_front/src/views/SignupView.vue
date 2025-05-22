<template>
  <div class="signup-container">
    <div class="welcome-message">
      <h2>Right Now Finance에 오신 것을 환영합니다!</h2>
      <p>회원가입 방식을 선택해주세요.</p>
    </div>

    <!-- 구글 회원가입 버튼 -->
    <div class="signup-options">
      <button @click="googleSignup" class="google-signup-btn">
        구글로 회원가입
      </button>

      <!-- 구분선 -->
      <div class="divider">
        <span>또는</span>
      </div>

      <!-- 일반 회원가입 폼 -->
      <form @submit.prevent="signup" class="signup-form">
        <div class="input-group">
          <label>이메일</label>
          <input v-model="email" type="email" required placeholder="이메일 주소를 입력하세요" />
        </div>
        <div class="input-group">
          <label>아이디</label>
          <input v-model="username" required placeholder="사용할 아이디를 입력하세요" />
        </div>
        <div class="input-group">
          <label>비밀번호</label>
          <input type="password" v-model="password1" required placeholder="비밀번호를 입력하세요" />
        </div>
        <div class="input-group">
          <label>비밀번호 확인</label>
          <input type="password" v-model="password2" required placeholder="비밀번호를 다시 입력하세요" />
        </div>
        <button type="submit" class="signup-submit-btn">회원가입</button>
        <div v-if="error" class="error">{{ error }}</div>
        <div v-if="message" class="success">{{ message }}</div>
      </form>
    </div>
  </div>
</template>

<style scoped>
.signup-container {
  max-width: 460px;
  margin: 60px auto;
  padding: 40px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.welcome-message {
  text-align: center;
  margin-bottom: 40px;
}

.welcome-icon {
  width: 80px;
  margin-bottom: 20px;
}

.welcome-message h2 {
  font-size: 24px;
  margin-bottom: 10px;
}

.welcome-message p {
  color: #666;
}

.signup-options {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.google-signup-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  background: white;
  cursor: pointer;
  font-size: 16px;
}

.google-signup-btn img {
  width: 20px;
}

.divider {
  text-align: center;
  position: relative;
  margin: 20px 0;
}

.divider::before,
.divider::after {
  content: "";
  position: absolute;
  top: 50%;
  width: 45%;
  height: 1px;
  background: #ddd;
}

.divider::before { left: 0; }
.divider::after { right: 0; }

.divider span {
  background: white;
  padding: 0 10px;
  color: #666;
  font-size: 14px;
}

.input-group {
  margin-bottom: 20px;
}

.input-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
}

.input-group input {
  width: 100%;
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 6px;
}

.signup-submit-btn {
  width: 100%;
  padding: 12px;
  background: #222;
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 16px;
  cursor: pointer;
}

.error { color: #e74c3c; margin-top: 16px; text-align: center; }
.success { color: #2ecc71; margin-top: 16px; text-align: center; }
</style>

<script>
import axios from 'axios';

export default {
  name: 'SignupView',
  data() {
    return {
      email: '',
      username: '',
      password1: '',
      password2: '',
      error: '',
      message: ''
    };
  },
  methods: {
    async signup() {
      this.error = '';
      this.message = '';
      
      if (this.password1 !== this.password2) {
        this.error = '비밀번호가 일치하지 않습니다.';
        return;
      }

      try {
        await axios.post('/api/accounts/registration/', {
          email: this.email,
          username: this.username,
          password1: this.password1,
          password2: this.password2
        });
        this.message = '회원가입이 완료되었습니다. 로그인 해주세요!';
        this.email = this.username = this.password1 = this.password2 = '';
      } catch (e) {
        this.error = e.response?.data?.error || '회원가입 실패';
      }
    },
    
    googleSignup() {
        const CLIENT_ID = '150576577796-1l7f110rc8g2v88eet6e1hld371el8cn.apps.googleusercontent.com';
        const REDIRECT_URI = encodeURIComponent('http://localhost:5173/google/callback');
        const SCOPE = encodeURIComponent('email profile');
        
        const authUrl = 
            `https://accounts.google.com/o/oauth2/v2/auth?` +
            `client_id=${CLIENT_ID}&` +
            `redirect_uri=${REDIRECT_URI}&` +
            `response_type=code&` +
            `scope=${SCOPE}&` +
            `access_type=offline&` +
            `prompt=consent`;
        
        window.location.href = authUrl;
    }
  }
};
</script>