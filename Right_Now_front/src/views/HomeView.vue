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

    <!-- 챗봇 플로팅 버튼 -->
    <div class="chatbot-floating-btn" @click="openChatbot" :class="{ 'active': isChatbotOpen }">
      <!-- 말풍선 -->
      <div class="chatbot-speech-bubble" v-if="!isChatbotOpen">
        24/7 상담가능
      </div>
      
      <div class="chatbot-icon">
        <img v-if="!isChatbotOpen" :src="chatbotImg" alt="Chatbot Icon" class="chatbot-icon-img">
        <img v-else :src="chatbotImg" alt="Chatbot Icon" class="chatbot-icon-img">
      </div>
      <div class="chatbot-pulse" v-if="!isChatbotOpen"></div>
    </div>

    <!-- 챗봇 플로팅 창 -->
    <div v-if="isChatbotOpen" class="chatbot-floating-window">
      <div class="chatbot-modal">
        <div class="chatbot-header">
          <div class="chatbot-title">
            <div class="chatbot-avatar">🤖</div>
            <div>
              <h3>Right Now 금융 AI 상담사</h3>
              <p>금융 관련 질문을 도와드릴게요!</p>
            </div>
          </div>
          <button class="close-btn" @click="closeChatbot">×</button>
        </div>
        
        <div class="chatbot-messages" ref="messagesContainer">
          <div 
            v-for="(message, index) in chatMessages" 
            :key="index"
            class="message"
            :class="{ 'user': message.type === 'user', 'bot': message.type === 'bot' }"
          >
            <div class="message-content">
              <div class="message-text">{{ message.text }}</div>
              <div class="message-time">{{ formatMessageTime(message.timestamp) }}</div>
            </div>
          </div>
          
          <div v-if="isTyping" class="message bot">
            <div class="message-content">
              <div class="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        </div>
        
        <!-- 추천 상품 목록 -->
        <div v-if="showProductRecommendations" class="product-recommendations">
          <div class="recommendations-header">
            <h4>🎯 맞춤 추천 상품</h4>
            <button @click="closeRecommendations" class="close-recommendations">×</button>
          </div>
          <div class="recommendations-list">
            <div 
              v-for="product in recommendedProducts" 
              :key="product.code"
              class="recommendation-item"
              @click="viewProductDetail(product)"
            >
              <div class="product-type">
                {{ product.type === 'deposit' ? '💰 예금' : '🏦 적금' }}
              </div>
              <div class="product-name">{{ product.name }}</div>
              <div class="product-bank">{{ product.bank }}</div>
              <div class="view-detail">자세히 보기 →</div>
            </div>
          </div>
        </div>
        
        <div class="chatbot-input">
          <div class="input-container">
            <input 
              v-model="chatInput"
              @keypress.enter="sendMessage"
              @keydown.enter.prevent="sendMessage"
              placeholder="금융 관련 질문을 입력해주세요..."
              :disabled="isTyping"
              class="chat-input"
              ref="chatInputRef"
            />
            <button 
              @click="sendMessage" 
              :disabled="!chatInput.trim() || isTyping"
              class="send-btn"
            >
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M2.01 21L23 12L2.01 3L2 10L17 12L2 14L2.01 21Z" fill="currentColor"/>
              </svg>
            </button>
          </div>
        </div>
      </div>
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
import chatbotImg from '@/assets/chatbot.png'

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

    // 챗봇 관련 상태
    const isChatbotOpen = ref(false)
    const chatMessages = ref([])
    const chatInput = ref('')
    const isTyping = ref(false)
    const messagesContainer = ref(null)
    const chatInputRef = ref(null)
    
    // 금융상품 추천을 위한 사용자 정보
    const userInfo = ref({
      salary: '',
      investment_type: '',
      saving_type: '',
      age: '',
      existing_products: ''
    })
    
    // 추천 상품 관련 상태
    const recommendedProducts = ref([])
    const showProductRecommendations = ref(false)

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

    // 챗봇 플로팅 창 열기/닫기
    const openChatbot = () => {
      isChatbotOpen.value = true
      // 첫 방문 시 환영 메시지
      if (chatMessages.value.length === 0) {
        chatMessages.value.push({
          type: 'bot',
          text: '안녕하세요! Right Now 금융 AI 상담사입니다. 🤖\n\n저는 금융 전문 AI로서 투자, 재테크, 보험, 대출 등에 대한 질문에 답변해드릴 수 있어요!\n\n💡 **새로운 기능**: 이제 여러분의 상황에 맞는 **맞춤형 금융상품 추천**도 받으실 수 있습니다!\n\n"금융상품 추천해줘" 또는 "적금 추천" 같은 말씀을 해주시면, 맞춤형 상품을 추천해드릴게요! 💰',
          timestamp: new Date()
        })
      }
      
      // 화면 크기에 따른 위치 조정
      adjustChatbotPosition()
      
      // 다음 틱에서 포커스 설정
      setTimeout(() => {
        if (chatInputRef.value) {
          chatInputRef.value.focus()
        }
        scrollToBottom()
      }, 100)
    }
    
    // 챗봇 위치 조정 (화면 밖으로 나가지 않도록)
    const adjustChatbotPosition = () => {
      // 뷰포트 높이 확인 후 동적 조정
      const viewportHeight = window.innerHeight
      const viewportWidth = window.innerWidth
      
      // 모바일에서 특별 처리
      if (viewportWidth <= 768) {
        // 작은 화면에서는 CSS 미디어 쿼리로 처리
        return
      }
      
      // 데스크톱에서 챗봇이 화면을 벗어나지 않도록 체크
      const chatbotHeight = Math.min(550, viewportHeight - 200)
      const minBottomSpace = 180
      
      if (chatbotHeight + minBottomSpace > viewportHeight) {
        // 화면이 너무 작으면 bottom 위치를 조정
        document.documentElement.style.setProperty('--chatbot-bottom', '20px')
      } else {
        document.documentElement.style.setProperty('--chatbot-bottom', '180px')
      }
    }

    const closeChatbot = () => {
      isChatbotOpen.value = false
    }
    
    // 챗봇 외부 클릭 감지 (옵션)
    const handleClickOutside = (event) => {
      if (isChatbotOpen.value && !event.target.closest('.chatbot-floating-window') && !event.target.closest('.chatbot-floating-btn')) {
        // 원한다면 외부 클릭시 닫기 (현재는 비활성화)
        // closeChatbot()
      }
    }

    // 메시지 전송 (금융상품 추천 기능 포함)
    const sendMessage = async () => {
      if (!chatInput.value.trim() || isTyping.value) return

      const userMessage = chatInput.value.trim()
      chatInput.value = ''

      // 사용자 메시지 추가
      chatMessages.value.push({
        type: 'user',
        text: userMessage,
        timestamp: new Date()
      })

      scrollToBottom()
      isTyping.value = true

      try {
        // 금융상품 추천 키워드 감지
        const recommendKeywords = ['추천', '상품', '예금', '적금', '저축', '투자', '금리', '은행']
        const isProductRecommendationRequest = recommendKeywords.some(keyword => 
          userMessage.includes(keyword)
        )

        if (isProductRecommendationRequest) {
          // 백엔드 금융상품 추천 API 호출
          const response = await axios.post('http://127.0.0.1:8000/finance/chatbot/recommend/', {
            message: userMessage,
            user_info: userInfo.value,
            conversation_history: chatMessages.value.slice(-10)
          })

          const data = response.data
          const botResponse = data.response
          
          // 봇 응답 추가
          chatMessages.value.push({
            type: 'bot',
            text: botResponse,
            timestamp: new Date()
          })

          // 추천 상품이 있으면 표시
          if (data.recommended_products && data.recommended_products.length > 0) {
            recommendedProducts.value = data.recommended_products
            showProductRecommendations.value = true
          }

        } else {
          // 기존 일반 챗봇 로직 (OpenAI Direct API)
          const apiKey = import.meta.env.VITE_OPENAI_API_KEY
          if (!apiKey) {
            throw new Error('OpenAI API 키가 설정되지 않았습니다.')
          }

          const response = await axios.post('https://api.openai.com/v1/chat/completions', {
            model: 'gpt-4o-mini',
            messages: [
              { 
                role: 'system', 
                content: `당신은 Right Now Finance의 친근한 금융 AI 상담사입니다. 한국어로 대답하며, 다음 규칙을 따라주세요:
                
                1. 금융, 투자, 재테크, 보험, 대출, 저축, 주식, 부동산 등 금융 관련한 질문에는 친절하게 대답합니다.
                2. 친근하고 이해하기 쉬운 말투로 설명해주세요.
                3. 맞춤형 금융상품 추천이 필요하다면 "금융상품 추천해줘"라고 말해달라고 안내해주세요.
                4. 답변은 3-4문단 이내로 간결하게 해주세요.
                5. 금융 외 질문에는 "죄송하지만 금융 관련 질문에만 답변드릴 수 있습니다. 금융, 투자, 재테크 등에 대해 궁금한 점이 있으시면 언제든 물어보세요!" 라고 답변해주세요.
                6. 이모지를 적절히 사용해서 친근감을 표현해주세요.` 
              },
              ...chatMessages.value.slice(-10).map(msg => ({
                role: msg.type === 'user' ? 'user' : 'assistant',
                content: msg.text
              })),
              { role: 'user', content: userMessage }
            ],
            temperature: 0.7,
            max_tokens: 500
          }, {
            headers: {
              'Authorization': `Bearer ${apiKey}`,
              'Content-Type': 'application/json'
            }
          })

          const botResponse = response.data.choices[0].message.content.trim()
          
          // 봇 응답 추가
          chatMessages.value.push({
            type: 'bot',
            text: botResponse,
            timestamp: new Date()
          })
        }

      } catch (error) {
        console.error('챗봇 응답 오류:', error)
        
        let errorMessage = '죄송합니다. 현재 서비스에 일시적인 문제가 발생했습니다. 잠시 후 다시 시도해주세요. 🙏'
        
        // 백엔드 API 오류인 경우
        if (error.response?.status === 500 && error.response?.data?.error?.includes('OpenAI API')) {
          errorMessage = '죄송합니다. 금융상품 추천 서비스가 일시적으로 이용할 수 없습니다. 관리자에게 문의해주세요. 🔧'
        }
        
        chatMessages.value.push({
          type: 'bot',
          text: errorMessage,
          timestamp: new Date()
        })
      } finally {
        isTyping.value = false
        scrollToBottom()
        // 입력창에 포커스 유지
        setTimeout(() => {
          if (chatInputRef.value) {
            chatInputRef.value.focus()
          }
        }, 100)
      }
    }
    
    // 추천 상품 상세보기
    const viewProductDetail = (product) => {
      if (product.type === 'deposit') {
        window.open(`/deposit/${product.code}`, '_blank')
      } else if (product.type === 'saving') {
        window.open(`/saving/${product.code}`, '_blank')
      }
    }
    
    // 추천 상품 목록 닫기
    const closeRecommendations = () => {
      showProductRecommendations.value = false
      recommendedProducts.value = []
    }

    // 메시지 시간 포맷팅
    const formatMessageTime = (timestamp) => {
      return new Date(timestamp).toLocaleTimeString('ko-KR', {
        hour: '2-digit',
        minute: '2-digit'
      })
    }

    // 스크롤을 맨 아래로
    const scrollToBottom = () => {
      setTimeout(() => {
        if (messagesContainer.value) {
          messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
        }
      }, 50)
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
      
      // 화면 크기 변경 시 챗봇 위치 조정
      window.addEventListener('resize', adjustChatbotPosition)
      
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
      
      // 이벤트 리스너 제거
      window.removeEventListener('resize', adjustChatbotPosition)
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
      formatVideoDate,
      isChatbotOpen,
      chatMessages,
      chatInput,
      isTyping,
      messagesContainer,
      chatInputRef,
      openChatbot,
      closeChatbot,
      sendMessage,
      formatMessageTime,
      scrollToBottom,
      chatbotImg,
      userInfo,
      recommendedProducts,
      showProductRecommendations,
      viewProductDetail,
      closeRecommendations,
      handleClickOutside,
      adjustChatbotPosition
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

/* 챗봇 플로팅 버튼 스타일 */
.chatbot-floating-btn {
  position: fixed;
  bottom: 30px;
  right: 30px;
  width: auto;
  height: auto;
  background: transparent;
  border-radius: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s ease;
  z-index: 1000;
  border: none;
}

.chatbot-speech-bubble {
  position: absolute;
  bottom: 100%;
  right: 0;
  background: linear-gradient(135deg, var(--primary), var(--secondary));
  color: white;
  padding: 20px 20px;
  border-radius: 20px;
  font-size: 1rem;
  font-weight: 600;
  white-space: nowrap;
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
  margin-bottom: 8px;
  animation: speechBounce 2s ease-in-out infinite;
}

.chatbot-speech-bubble::after {
  content: '';
  position: absolute;
  top: 100%;
  right: 12px;
  width: 0;
  height: 0;
  border-left: 6px solid transparent;
  border-right: 6px solid transparent;
  border-top: 8px solid var(--primary);
}

@keyframes speechBounce {
  0%, 100% {
    transform: translateY(0);
    opacity: 0.9;
  }
  50% {
    transform: translateY(-3px);
    opacity: 1;
  }
}

.chatbot-floating-btn:hover {
  transform: translateY(-3px) scale(1.1);
}

.chatbot-floating-btn:hover .chatbot-speech-bubble {
  transform: translateY(-6px);
  animation: none;
  opacity: 1;
}

.chatbot-floating-btn.active {
  transform: scale(1.05);
}

.chatbot-icon {
  position: relative;
  z-index: 2;
  filter: drop-shadow(0 4px 8px rgba(99, 102, 241, 0.3));
  transition: all 0.3s ease;
}

.chatbot-icon:hover {
  filter: drop-shadow(0 6px 12px rgba(99, 102, 241, 0.4));
}

.chatbot-icon-img {
  width: 120px;
  height: 120px;
  object-fit: contain;
}

.chatbot-pulse {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: rgba(99, 102, 241, 0.2);
  animation: pulse 2s ease-in-out infinite;
  z-index: 1;
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
    opacity: 1;
  }
  50% {
    transform: scale(1.2);
    opacity: 0.3;
  }
}

/* 챗봇 플로팅 창 스타일 */
.chatbot-floating-window {
  position: fixed;
  bottom: var(--chatbot-bottom, 180px);
  right: 30px;
  z-index: 1200;
  animation: slideUp 0.3s ease-out;
  max-height: calc(100vh - 200px);
  overflow: visible;
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.chatbot-modal {
  width: 380px;
  height: min(550px, calc(100vh - 200px));
  max-height: calc(100vh - 200px);
  background: var(--darker-bg);
  border-radius: 20px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.25);
  border: 1px solid rgba(99, 102, 241, 0.2);
  position: relative;
}

.chatbot-modal::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(145deg, rgba(99, 102, 241, 0.02), rgba(6, 182, 212, 0.02));
  pointer-events: none;
  border-radius: 20px;
}

.chatbot-header {
  background: linear-gradient(135deg, var(--primary), var(--secondary));
  padding: 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  color: white;
  position: relative;
  z-index: 1;
  cursor: move;
  user-select: none;
}

.chatbot-header::after {
  content: '⋮⋮';
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  font-size: 16px;
  opacity: 0.3;
  letter-spacing: 2px;
  pointer-events: none;
}

.chatbot-title {
  display: flex;
  align-items: center;
  gap: 12px;
}

.chatbot-avatar {
  width: 40px;
  height: 40px;
  background: linear-gradient(145deg, #e2e8f0, #cbd5e0);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.chatbot-title h3 {
  margin: 0;
  font-size: 1.1rem;
  font-weight: 600;
}

.chatbot-title p {
  margin: 2px 0 0 0;
  font-size: 0.85rem;
  opacity: 0.9;
}

.close-btn {
  background: none;
  border: none;
  color: white;
  font-size: 24px;
  cursor: pointer;
  padding: 4px;
  border-radius: 4px;
  transition: background 0.2s ease;
}

.close-btn:hover {
  background: rgba(255, 255, 255, 0.1);
}

.chatbot-messages {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 16px;
  background: var(--darker-bg);
  min-height: 0;
}

.chatbot-messages::-webkit-scrollbar {
  width: 6px;
}

.chatbot-messages::-webkit-scrollbar-track {
  background: rgba(99, 102, 241, 0.1);
  border-radius: 3px;
}

.chatbot-messages::-webkit-scrollbar-thumb {
  background: rgba(99, 102, 241, 0.3);
  border-radius: 3px;
}

.message {
  display: flex;
  justify-content: flex-start;
  margin-bottom: 8px;
}

.message.user {
  justify-content: flex-end;
}

.message-content {
  max-width: 80%;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.message-text {
  padding: 12px 16px;
  border-radius: 18px;
  font-size: 0.9rem;
  line-height: 1.4;
  white-space: pre-wrap;
  word-wrap: break-word;
}

.message.bot .message-text {
  background: rgba(99, 102, 241, 0.1);
  color: var(--text-primary);
  border-bottom-left-radius: 6px;
}

.message.user .message-text {
  background: linear-gradient(135deg, var(--primary), var(--secondary));
  color: white;
  border-bottom-right-radius: 6px;
}

.message-time {
  font-size: 0.7rem;
  color: var(--text-secondary);
  opacity: 0.7;
  padding: 0 4px;
}

.message.user .message-time {
  text-align: right;
}

.typing-indicator {
  display: flex;
  gap: 4px;
  padding: 12px 16px;
  background: rgba(99, 102, 241, 0.1);
  border-radius: 18px;
  border-bottom-left-radius: 6px;
}

.typing-indicator span {
  width: 8px;
  height: 8px;
  background: var(--primary);
  border-radius: 50%;
  animation: typing-dot 1.4s ease-in-out infinite;
}

.typing-indicator span:nth-child(2) {
  animation-delay: 0.2s;
}

.typing-indicator span:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes typing-dot {
  0%, 60%, 100% {
    transform: translateY(0);
    opacity: 0.4;
  }
  30% {
    transform: translateY(-10px);
    opacity: 1;
  }
}

.chatbot-input {
  padding: 20px;
  background: rgba(99, 102, 241, 0.05);
  border-top: 1px solid rgba(99, 102, 241, 0.1);
}

.input-container {
  display: flex;
  gap: 8px;
  align-items: center;
}

.chat-input {
  flex: 1;
  padding: 12px 16px;
  border: 1px solid rgba(99, 102, 241, 0.2);
  border-radius: 25px;
  background: var(--darker-bg);
  color: var(--text-primary);
  font-size: 0.9rem;
  outline: none;
  transition: border-color 0.2s ease;
}

.chat-input:focus {
  border-color: var(--primary);
  box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
}

.chat-input:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.send-btn {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  border: none;
  background: linear-gradient(135deg, var(--primary), var(--secondary));
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s ease;
}

.send-btn:hover:not(:disabled) {
  transform: scale(1.05);
  box-shadow: 0 4px 15px rgba(99, 102, 241, 0.3);
}

.send-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  transform: none;
}

/* 추천 상품 스타일 */
.product-recommendations {
  background: rgba(99, 102, 241, 0.02);
  border-top: 1px solid rgba(99, 102, 241, 0.1);
  border-bottom: 1px solid rgba(99, 102, 241, 0.1);
  max-height: 200px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
}

.recommendations-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px 12px 20px;
  background: var(--darker-bg);
  border-bottom: 1px solid rgba(99, 102, 241, 0.1);
  flex-shrink: 0;
  z-index: 10;
}

.recommendations-header h4 {
  margin: 0;
  color: var(--primary);
  font-size: 1rem;
  font-weight: 600;
}

.close-recommendations {
  background: none;
  border: none;
  color: var(--text-secondary);
  font-size: 18px;
  cursor: pointer;
  padding: 4px;
  border-radius: 4px;
  transition: background 0.2s ease;
}

.close-recommendations:hover {
  background: rgba(99, 102, 241, 0.1);
  color: var(--primary);
}

.recommendations-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 12px 20px 16px 20px;
  overflow-y: auto;
  flex: 1;
  min-height: 0;
}

.recommendations-list::-webkit-scrollbar {
  width: 4px;
}

.recommendations-list::-webkit-scrollbar-track {
  background: rgba(99, 102, 241, 0.05);
  border-radius: 2px;
}

.recommendations-list::-webkit-scrollbar-thumb {
  background: rgba(99, 102, 241, 0.3);
  border-radius: 2px;
}

.recommendations-list::-webkit-scrollbar-thumb:hover {
  background: rgba(99, 102, 241, 0.5);
}

.recommendation-item {
  background: white;
  border: 1px solid rgba(99, 102, 241, 0.15);
  border-radius: 8px;
  padding: 12px;
  cursor: pointer;
  transition: all 0.2s ease;
  color: #333;
}

.recommendation-item:hover {
  border-color: var(--primary);
  box-shadow: 0 2px 8px rgba(99, 102, 241, 0.15);
  transform: translateY(-1px);
}

.product-type {
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--primary);
  margin-bottom: 4px;
}

.product-name {
  font-size: 0.9rem;
  font-weight: 600;
  color: #333;
  margin-bottom: 2px;
  display: -webkit-box;
  -webkit-line-clamp: 1;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.product-bank {
  font-size: 0.8rem;
  color: #666;
  margin-bottom: 4px;
}

.view-detail {
  font-size: 0.75rem;
  color: var(--primary);
  font-weight: 500;
}

/* 모바일 반응형 */
@media (max-width: 768px) {
  .chatbot-floating-btn {
    bottom: 20px;
    right: 20px;
  }
  
  .chatbot-floating-btn .chatbot-icon-img {
    width: 60px;
    height: 60px;
  }
  
  .chatbot-speech-bubble {
    font-size: 2rem;
    padding: 6px 10px;
    margin-bottom: 6px;
  }
  
  .chatbot-speech-bubble::after {
    right: 10px;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid var(--primary);
  }
  
  .chatbot-pulse {
    width: 70px;
    height: 70px;
  }
  
  .chatbot-floating-window {
    bottom: 80px;
    right: 20px;
    max-height: calc(100vh - 100px);
  }
  
  .chatbot-modal {
    width: min(320px, calc(100vw - 40px));
    height: min(480px, calc(100vh - 100px));
    max-height: calc(100vh - 100px);
  }
  
  .chatbot-header {
    padding: 16px;
  }
  
  .chatbot-messages {
    padding: 16px;
  }
  
  .chatbot-input {
    padding: 16px;
  }
  
  .product-recommendations {
    max-height: 150px;
  }
  
  .recommendations-header {
    padding: 12px 16px 10px 16px;
  }
  
  .recommendations-list {
    padding: 10px 16px 12px 16px;
  }
  
  .recommendation-item {
    padding: 10px;
  }
  
      .message-content {
      max-width: 85%;
    }
  }
  
  /* 매우 작은 화면 (iPhone SE 등) */
  @media (max-height: 600px) {
    .chatbot-floating-window {
      bottom: 60px;
      max-height: calc(100vh - 80px);
    }
    
    .chatbot-modal {
      height: min(400px, calc(100vh - 80px));
      max-height: calc(100vh - 80px);
    }
    
    .chatbot-header {
      padding: 15px;
    }
    
    .chatbot-messages {
      padding: 15px;
    }
    
    .chatbot-input {
      padding: 12px;
    }
    
    .product-recommendations {
      max-height: 120px;
    }
    
    .recommendations-header {
      padding: 10px 15px 8px 15px;
    }
    
    .recommendations-list {
      padding: 8px 15px 10px 15px;
    }
  }
  
  /* 가로 모드 모바일 */
  @media (max-width: 768px) and (max-height: 500px) {
    .chatbot-floating-window {
      bottom: 20px;
      right: 15px;
      max-height: calc(100vh - 40px);
    }
    
    .chatbot-modal {
      width: min(280px, calc(100vw - 30px));
      height: min(350px, calc(100vh - 40px));
      max-height: calc(100vh - 40px);
    }
    
    .product-recommendations {
      max-height: 100px;
    }
    
    .recommendations-header {
      padding: 8px 12px 6px 12px;
    }
    
    .recommendations-header h4 {
      font-size: 0.9rem;
    }
    
    .recommendations-list {
      padding: 6px 12px 8px 12px;
    }
    
    .recommendation-item {
      padding: 8px;
    }
  }
</style> 
