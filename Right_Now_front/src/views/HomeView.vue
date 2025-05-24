<template>
  <div class="main-page">
    <div class="container">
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
          <div class="loading-spinner"></div>
          <p>금융 키워드 생성 중...</p>
        </div>
        <div class="keywords" v-if="!isKeywordLoading && financialKeywords.length">
          <span 
            v-for="(keyword, index) in financialKeywords" 
            :key="index"
            class="keyword-tag"
            @click="handleKeywordClick(keyword)"
          >
            #{{ keyword }}
          </span>
        </div>
      </section>

      <!-- 키워드 검색 결과 섹션 -->
      <section v-if="selectedKeyword" class="video-results-section">
        <h2>'{{ selectedKeyword }}' 관련 영상</h2>
        
        <div v-if="isVideoLoading" class="loading-container">
          <div class="loading-spinner"></div>
          <p>관련 영상을 불러오는 중...</p>
        </div>

        <div v-else-if="videoResults.length" class="video-grid">
          <div 
            v-for="video in videoResults" 
            :key="video.id.videoId"
            class="video-card"
            @click="goToVideoDetail(video)"
          >
            <img 
              :src="video.snippet.thumbnails.medium.url" 
              :alt="video.snippet.title"
              class="video-thumbnail"
            />
            <div class="video-info">
              <h3 class="video-title">{{ video.snippet.title }}</h3>
              <p class="video-channel">{{ video.snippet.channelTitle }}</p>
              <p class="video-date">{{ formatVideoDate(video.snippet.publishedAt) }}</p>
            </div>
          </div>
        </div>

        <div v-else class="no-results">
          <p>'{{ selectedKeyword }}'에 대한 영상을 찾을 수 없습니다.</p>
        </div>
      </section>
    </div>
  </div>
</template>

<script>
import { useFinanceStore } from '@/stores/financeStore';
import { useYoutubeStore } from '@/stores/youtubeStore';
import { ref, onMounted, onUnmounted } from 'vue';
import { useRouter } from 'vue-router';
import axios from 'axios'
import coinsGif from '@/assets/coins.gif'

export default {
  name: 'HomeView',
  setup() {
    const financeStore = useFinanceStore();
    const router = useRouter();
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
    
    // 비디오 검색 관련 상태
    const selectedKeyword = ref('')
    const isVideoLoading = ref(false)
    const videoResults = ref([])

    const loadKeywords = async () => {
      isKeywordLoading.value = true
      try {
        const apiKey = import.meta.env.VITE_OPENAI_API_KEY
        if (!apiKey) {
          throw new Error('OpenAI API 키가 설정되지 않았습니다.')
        }

        const response = await axios.post('https://api.openai.com/v1/chat/completions', {
          model: 'gpt-4o-mini',
          messages: [
            { 
              role: 'system', 
              content: '당신은 금융 전문가입니다. 매번 다른 금융 관련 키워드를 생성해주세요.' 
            },
            { 
              role: 'user', 
              content: '현재 트렌드에 맞는 금융 관련 키워드 20개를 한국어로 쉼표로 구분해서 알려줘. 불필요한 설명 없이 키워드만 나열해줘.' 
            }
          ],
          temperature: 0.9, // 더 다양한 응답을 위해 temperature 증가
          max_tokens: 150
        }, {
          headers: {
            'Authorization': `Bearer ${apiKey}`,
            'Content-Type': 'application/json'
          }
        })

        if (!response.data.choices?.[0]?.message?.content) {
          throw new Error('API 응답 형식이 올바르지 않습니다.')
        }

        const content = response.data.choices[0].message.content.trim()
        const blacklist = [
          '예요', 
          '이렇게요', 
          '합니다', 
          '것입니다', 
          '알겠습니다', 
          '감사합니다', 
          '결과입니다'
        ]
        
        const keywords = content
          .split(',')
          .map(k => k.trim().toLowerCase().replace(/^[0-9]+[.)]?\s*/, '').replace(/[^가-힣a-zA-Z0-9]+/g, ''))
          .filter(k => k.length >= 2 && !blacklist.includes(k))

        if (keywords.length === 0) {
          throw new Error('유효한 키워드가 생성되지 않았습니다.')
        }

        // 키워드 순서를 무작위로 섞기
        financialKeywords.value = keywords.sort(() => Math.random() - 0.5)
      } catch (error) {
        console.error('❗금융 키워드 로딩 오류:', error)
        // 에러 발생 시 기본 키워드 사용 (순서 무작위)
        const defaultKeywords = [
          '주식투자', 
          '금리인상', 
          '재테크', 
          '부동산시장', 
          '주택담보대출', 
          '연금저축', 
          '주식시장', 
          '금융상품',
          '채권투자', 
          '예금이자', 
          'ETF투자', 
          '주식분석',
          '펀드투자', 
          '주식매매', 
          '투자전략', 
          '자산관리',
          '주식시세', 
          '투자심리', 
          '주식공부', 
          '주식기초'
        ]
        financialKeywords.value = defaultKeywords.sort(() => Math.random() - 0.5)
      } finally {
        isKeywordLoading.value = false
      }
    }

    // 키워드 클릭 이벤트 핸들러
    const handleKeywordClick = async (keyword) => {
      console.log('선택된 키워드:', keyword)
      selectedKeyword.value = keyword
      isVideoLoading.value = true
      videoResults.value = []
      
      try {
        // YouTube 스토어 import
        const youtubeStore = useYoutubeStore()
        
        // 키워드로 YouTube 검색 실행 (홈페이지에서 결과 표시)
        const results = await youtubeStore.searchVideosByKeyword(keyword)
        videoResults.value = results
        
        // 검색 결과와 키워드를 localStorage에 저장
        localStorage.setItem('homeKeywordSearchResults', JSON.stringify({
          keyword,
          results,
          timestamp: Date.now()
        }))
        
        // 결과 섹션으로 스크롤
        setTimeout(() => {
          const resultsSection = document.querySelector('.video-results-section')
          if (resultsSection) {
            resultsSection.scrollIntoView({ behavior: 'smooth' })
          }
        }, 100)
      } catch (error) {
        console.error('키워드 검색 오류:', error)
        videoResults.value = []
      } finally {
        isVideoLoading.value = false
      }
    }

    // 비디오 상세 페이지로 이동
    const goToVideoDetail = (video) => {
      // 비디오 데이터를 스토어에 저장
      const youtubeStore = useYoutubeStore()
      youtubeStore.setDecodedVideo(video)
      
      // 비디오 상세 페이지로 이동
      router.push({ name: 'VideoDetail', params: { id: video.id.videoId } })
    }

    // 날짜 포맷팅
    const formatVideoDate = (dateString) => {
      const date = new Date(dateString)
      return date.toLocaleDateString('ko-KR', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
      })
    }

    onMounted(() => {
      // 페이지 접근 시 플래그 설정 (새로고침 감지용)
      sessionStorage.setItem('homePageVisited', 'true')
      
      // 애니메이션 후 hero-text 표시 (모든 글자 표시 완료 후 0.5초 지연)
      setTimeout(() => {
        showHeroText.value = true
      }, titleText.length * 150 + 500)

      // 키워드 로드
      loadKeywords()
      
      // 저장된 검색 결과 복원 (새로고침이 아닌 경우)
      const savedSearchData = localStorage.getItem('homeKeywordSearchResults')
      const wasRefreshed = !sessionStorage.getItem('navigatedFromOtherPage')
      
      if (savedSearchData && !wasRefreshed) {
        try {
          const parsedData = JSON.parse(savedSearchData)
          // 1시간 내의 데이터만 복원 (3600000ms = 1시간)
          const oneHour = 60 * 60 * 1000
          if (Date.now() - parsedData.timestamp < oneHour) {
            selectedKeyword.value = parsedData.keyword
            videoResults.value = parsedData.results
            console.log('저장된 검색 결과 복원:', parsedData.keyword, parsedData.results.length)
          } else {
            // 오래된 데이터는 삭제
            localStorage.removeItem('homeKeywordSearchResults')
          }
        } catch (e) {
          console.error('저장된 검색 결과 파싱 오류:', e)
          localStorage.removeItem('homeKeywordSearchResults')
        }
      } else if (wasRefreshed) {
        // 새로고침된 경우 검색 결과 초기화
        localStorage.removeItem('homeKeywordSearchResults')
        selectedKeyword.value = ''
        videoResults.value = []
        console.log('새로고침 감지: 검색 결과 초기화')
      }
      
      // 네비게이션 플래그 초기화
      sessionStorage.removeItem('navigatedFromOtherPage')
    })
    
    onUnmounted(() => {
      // 다른 페이지로 이동할 때 플래그 설정
      sessionStorage.setItem('navigatedFromOtherPage', 'true')
    })

    return {
      isAdmin,
      isLoading,
      message,
      isSuccess,
      titleText,
      showHeroText,
      isKeywordLoading,
      financialKeywords,
      handleKeywordClick,
      selectedKeyword,
      isVideoLoading,
      videoResults,
      goToVideoDetail,
      formatVideoDate
    };
  }
}
</script>

<style scoped>
.main-page {
  background: var(--darker-bg);
  color: var(--text-primary);
  min-height: 100vh;
  width: 100%;
  position: relative;
  overflow: hidden;
}

.main-page::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: radial-gradient(
    circle at 30% 30%, 
    rgba(99, 102, 241, 0.08), 
    transparent 40%
  );
  pointer-events: none;
  z-index: 0;
}

.main-page::after {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: radial-gradient(
    circle at 70% 70%, 
    rgba(6, 182, 212, 0.08), 
    transparent 40%
  );
  pointer-events: none;
  z-index: 0;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
  position: relative;
  z-index: 1;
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
  font-weight: 700;
  background: linear-gradient(to right, var(--primary), var(--secondary), var(--accent));
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  text-shadow: 0 0 20px rgba(99, 102, 241, 0.3);
}

.char {
  color: white;
  opacity: 0;
  animation: typing 0.5s forwards;
  position: relative;
}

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
  margin: 80px 0;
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
  color: var(--text-secondary);
  margin-bottom: 32px;
  line-height: 1.5;
}

.detail-btn {
  background: linear-gradient(to right, var(--primary), var(--accent));
  color: white;
  border: none;
  border-radius: 8px;
  padding: 12px 32px;
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
  box-shadow: 0 0 15px rgba(99, 102, 241, 0.3);
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.detail-btn::before {
  content: '';
  position: absolute;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  background: linear-gradient(
    45deg,
    transparent 40%,
    rgba(255, 255, 255, 0.2) 45%,
    rgba(255, 255, 255, 0.4) 50%,
    rgba(255, 255, 255, 0.2) 55%,
    transparent 60%
  );
  transition: transform 0.5s ease;
  transform: translateX(-100%) translateY(-100%) rotate(45deg);
  z-index: 1;
}

.detail-btn:hover {
  transform: translateY(-3px);
  box-shadow: 0 0 20px rgba(99, 102, 241, 0.5);
}

.detail-btn:hover::before {
  transform: translateX(100%) translateY(100%) rotate(45deg);
}

.detail-btn span {
  position: relative;
  z-index: 2;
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
  position: relative;
}

.news-section::before {
  content: '';
  position: absolute;
  top: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 100px;
  height: 1px;
  background: linear-gradient(to right, transparent, var(--primary), transparent);
}

.news-section h2 {
  font-size: 1.8rem;
  font-weight: 600;
  margin-bottom: 40px;
  background: linear-gradient(to right, var(--primary), var(--secondary));
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  display: inline-block;
}

.hashtag-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
  color: var(--text-secondary);
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 4px solid rgba(99, 102, 241, 0.1);
  border-left-color: var(--primary);
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.keywords {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  justify-content: center;
}

.keyword-tag {
  background: rgba(99, 102, 241, 0.1);
  color: var(--text-primary);
  padding: 8px 16px;
  border-radius: 999px;
  font-weight: 500;
  font-size: 0.95rem;
  cursor: pointer;
  transition: all 0.3s ease;
  border: 1px solid rgba(99, 102, 241, 0.2);
}

.keyword-tag:hover {
  background: rgba(99, 102, 241, 0.2);
  border-color: rgba(99, 102, 241, 0.4);
  transform: translateY(-2px);
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2);
}

@media (max-width: 768px) {
  .main-hero {
    flex-direction: column;
    text-align: center;
    margin: 40px 0;
  }
  
  .animated-text {
    font-size: 2.5rem;
  }
  
  .hero-text p {
    font-size: 1rem;
  }
  
  .detail-btn {
    padding: 10px 24px;
    font-size: 1rem;
  }
  
  .keyword-tag {
    font-size: 0.85rem;
  }
}

/* 비디오 검색 결과 섹션 스타일 */
.video-results-section {
  padding: 60px 0;
  border-top: 1px solid rgba(99, 102, 241, 0.1);
  margin-top: 40px;
}

.video-results-section h2 {
  font-size: 1.6rem;
  font-weight: 600;
  margin-bottom: 32px;
  text-align: center;
  background: linear-gradient(to right, var(--primary), var(--secondary));
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  display: inline-block;
  width: 100%;
}

.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
  color: var(--text-secondary);
  margin: 40px 0;
}

.video-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 24px;
  margin-top: 24px;
}

.video-card {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 12px;
  overflow: hidden;
  cursor: pointer;
  transition: all 0.3s ease;
  border: 1px solid rgba(99, 102, 241, 0.1);
}

.video-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
  border-color: rgba(99, 102, 241, 0.3);
}

.video-thumbnail {
  width: 100%;
  aspect-ratio: 16/9;
  object-fit: cover;
}

.video-info {
  padding: 16px;
}

.video-title {
  font-size: 1rem;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 8px;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.video-channel {
  font-size: 0.85rem;
  color: var(--text-secondary);
  margin-bottom: 4px;
}

.video-date {
  font-size: 0.75rem;
  color: #9ca3af;
  margin: 0;
}

.no-results {
  text-align: center;
  color: var(--text-secondary);
  margin: 40px 0;
  font-size: 1.1rem;
}

@media (max-width: 768px) {
  .video-grid {
    grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
    gap: 16px;
  }
  
  .video-results-section {
    padding: 40px 0;
  }
}
</style> 
