<template>
  <div class="main-page">
    <div class="container">
      <!-- 상단 네비게이션 -->
      <nav class="navbar">
        <div class="logo">
          Right Now Finance
        </div>
        <ul class="menu">
          <li><router-link to="/deposit" class="menu-item">정기예금</router-link></li>
          <li><router-link to="/saving" class="menu-item">적금</router-link></li>
        </ul>
        <button class="start-btn">시작하기</button>
      </nav>

      <!-- 메인 홍보 영역 -->
      <section class="main-hero">
        <div class="logo animated-text" ref="animatedLogo">
          <span v-for="(char, index) in titleText" :key="index" 
                :style="{ animationDelay: `${index * 150}ms` }"
                class="char">
            {{ char }}
          </span>
        </div>
        
        <div class="hero-text" :class="{ 'show': showHeroText }">
          <p>금융의 문턱을 낮추기 위한<br>Right Now Finance의 이야기를 유튜브에서 만나보세요.</p>
          <button class="detail-btn">자세히 보기</button>
        </div>
      </section>

      <!-- 하단 금융 키워드 영역 -->
      <section class="news-section">
        <h2>요즘 사람들의 금융 키워드</h2>
        <div v-if="isKeywordLoading" class="hashtag-loading">
          <img src="/src/assets/coins.gif" alt="Loading" class="loading-gif" />
          <p>금융 키워드 생성 중...</p>
        </div>
        <div class="keywords" v-if="!isKeywordLoading && financialKeywords.length">
          <span 
            v-for="(keyword, index) in financialKeywords" 
            :key="index"
            class="keyword-tag"
          >
            #{{ keyword }}
          </span>
        </div>
      </section>
    </div>
  </div>
</template>

<script>
import { useFinanceStore } from '@/stores/finance';
import { ref, onMounted } from 'vue';
import axios from 'axios'

export default {
  name: 'HomeView',
  setup() {
    const financeStore = useFinanceStore();
    const isAdmin = ref(true); // 실제로는 사용자 권한에 따라 설정
    const isLoading = ref(false);
    const message = ref('');
    const isSuccess = ref(false);
    
    const showMessage = (msg, success) => {
      message.value = msg;
      isSuccess.value = success;
      setTimeout(() => {
        message.value = '';
      }, 3000);
    };

    const titleText = "Right Now Finance"
    const showHeroText = ref(false)
    const isKeywordLoading = ref(true)
    const financialKeywords = ref([])

    // 임시 키워드 데이터
    const tempKeywords = [
      '주식투자', '금리인상', '재테크', '부동산시장', 
      '주택담보대출', '연금저축', '주식시장', '금융상품',
      '채권투자', '예금이자', 'ETF투자', '주식분석'
    ]

    onMounted(() => {
      // 애니메이션 후 hero-text 표시 (모든 글자 표시 완료 후 0.5초 지연)
      setTimeout(() => {
        showHeroText.value = true
      }, titleText.length * 150 + 500)

      // 임시로 2초 후에 키워드 표시
      setTimeout(() => {
        financialKeywords.value = tempKeywords
        isKeywordLoading.value = false
      }, 2000)
    })
    
    return {
      isAdmin,
      isLoading,
      message,
      isSuccess,
    };
  }
}
</script>

<style scoped>
.home {
  text-align: center;
  padding: 30px;
}

.admin-actions {
  margin: 20px 0;
  padding: 20px;
  background-color: #f8f9fa;
  border-radius: 8px;
  max-width: 600px;
  margin: 20px auto;
}

.action-buttons {
  display: flex;
  justify-content: center;
  gap: 15px;
}

.action-buttons button {
  background-color: #4CAF50;
  color: white;
  border: none;
  padding: 10px 15px;
  border-radius: 5px;
  cursor: pointer;
  font-weight: bold;
  transition: background-color 0.3s;
}

.action-buttons button:hover {
  background-color: #45a049;
}

.action-buttons button:disabled {
  background-color: #cccccc;
  cursor: not-allowed;
}

.message {
  margin-top: 15px;
  padding: 10px;
  border-radius: 5px;
}

.success {
  background-color: #d4edda;
  color: #155724;
}

.error {
  background-color: #f8d7da;
  color: #721c24;
}

.menu-container {
  display: flex;
  justify-content: center;
  gap: 20px;
  margin-top: 30px;
}

.menu-item {
  background-color: #4CAF50;
  color: white;
  padding: 15px 30px;
  text-decoration: none;
  border-radius: 5px;
  font-weight: bold;
  transition: background-color 0.3s;
}

.menu-item:hover {
  background-color: #45a049;
}

.main-page {
  background: #fff;
  color: #222;
  min-height: 100vh;
  width: 100%;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.navbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 24px 0;
}

.logo {
  font-weight: bold;
  font-size: 2.2rem;
  display: flex;
  align-items: center;
  gap: 8px;
  font-family: 'Great Vibes', cursive;
  color: #1a1a1a;
}

/* 애니메이션 텍스트 스타일 */
.animated-text {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  margin: 0 auto 30px auto;
  font-size: 3.2rem;
}

.char {
  opacity: 0;
  animation: typing 0.5s forwards;
  position: relative;
}

/* .char::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  width: 100%;
  height: 2px;
  background: #1a1a1a;
  transform: scaleX(0);
  transform-origin: left;
  animation: underline 0.3s forwards;
  animation-delay: inherit;
} */

@keyframes typing {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes underline {
  from {
    transform: scaleX(0);
  }
  to {
    transform: scaleX(1);
  }
}

.hero-text {
  opacity: 0;
  transform: translateY(20px);
  transition: all 0.8s ease;
}

.hero-text.show {
  opacity: 1;
  transform: translateY(0);
}

.logo-img {
  width: 32px;
}

.menu {
  display: flex;
  gap: 24px;
  list-style: none;
  padding: 0;
}

.menu li {
  cursor: pointer;
  font-weight: 500;
}

.start-btn {
  background: transparent;
  color: #222;
  border: 1px solid #222;
  border-radius: 20px;
  padding: 8px 20px;
  font-size: 0.95rem;
  cursor: pointer;
}

.main-hero {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 30px;
  margin: 60px 0;
  text-align: center;
}

.hero-text h1 {
  font-size: 2.6rem;
  font-weight: bold;
  margin-bottom: 24px;
  line-height: 1.2;
}

.hero-text p {
  font-size: 1.15rem;
  color: #666;
  margin-bottom: 32px;
  line-height: 1.5;
}

.detail-btn {
  background: #222;
  color: #fff;
  border: none;
  border-radius: 20px;
  padding: 12px 32px;
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
}

/* 기존 스타일 유지 */
.hero-image {
  position: relative;
  flex-shrink: 0;
}

.hero-image img {
  width: 420px;
  border-radius: 16px;
}

.logo-overlay {
  position: absolute;
  bottom: 24px;
  left: 24px;
  display: flex;
  gap: 12px;
  background: rgba(255,255,255,0.9);
  padding: 8px 16px;
  border-radius: 12px;
}

.logo-overlay img {
  height: 24px;
  width: auto;
}

.news-section {
  padding: 60px 0;
  text-align: center;
}

.news-section h2 {
  font-size: 1.8rem;
  font-weight: 600;
  margin-bottom: 40px;
}

.hashtag-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
}

.loading-gif {
  width: 60px;
}

.keywords {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  justify-content: center;
}

.keyword-tag {
  background: #f3f4f6;
  color: #374151;
  padding: 8px 16px;
  border-radius: 999px;
  font-weight: 500;
  font-size: 0.95rem;
  cursor: pointer;
  transition: all 0.2s ease;
}

.keyword-tag:hover {
  background: #222;
  color: #fff;
}

@media (max-width: 768px) {
  .main-hero {
    flex-direction: column;
    text-align: center;
  }
  
  .hero-image img {
    width: 100%;
    max-width: 420px;
  }
  
  .menu {
    display: none;
  }
}
</style> 
