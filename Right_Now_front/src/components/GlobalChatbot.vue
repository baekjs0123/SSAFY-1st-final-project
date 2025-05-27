<template>
  <div>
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
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'
import axios from 'axios'
import chatbotImg from '@/assets/chatbot.png'

export default {
  name: 'GlobalChatbot',
  setup() {
    const router = useRouter()
    const authStore = useAuthStore()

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

    // 대화 기록을 localStorage에 저장/불러오기
    const loadChatHistory = () => {
      try {
        const savedMessages = localStorage.getItem('chatbot_messages')
        const savedUserInfo = localStorage.getItem('chatbot_user_info')
        const savedRecommendations = localStorage.getItem('chatbot_recommendations')
        
        if (savedMessages) {
          const messages = JSON.parse(savedMessages)
          chatMessages.value = messages.map(msg => ({
            ...msg,
            timestamp: new Date(msg.timestamp)
          }))
        }
        
        if (savedUserInfo) {
          userInfo.value = JSON.parse(savedUserInfo)
        }

        if (savedRecommendations) {
          const recommendations = JSON.parse(savedRecommendations)
          recommendedProducts.value = recommendations.products
          showProductRecommendations.value = recommendations.show
        }
        
        // 대화가 없다면 환영 메시지 추가
        if (chatMessages.value.length === 0) {
          chatMessages.value.push({
            type: 'bot',
            text: '안녕하세요! Right Now 금융 AI 상담사입니다. 🤖\n\n저는 금융 전문 AI로서 투자, 재테크, 보험, 대출 등에 대한 질문에 답변해드릴 수 있어요!\n\n💡 **새로운 기능**: 이제 여러분의 상황에 맞는 **맞춤형 금융상품 추천**도 받으실 수 있습니다!\n\n"금융상품 추천해줘", "예금 추천", "적금 추천" 같은 말씀을 해주시면, 맞춤형 상품을 추천해드릴게요! 💰',
            timestamp: new Date()
          })
          saveChatHistory()
        }
      } catch (error) {
        console.error('대화 기록 불러오기 실패:', error)
      }
    }

    const saveChatHistory = () => {
      try {
        localStorage.setItem('chatbot_messages', JSON.stringify(chatMessages.value))
        localStorage.setItem('chatbot_user_info', JSON.stringify(userInfo.value))
        localStorage.setItem('chatbot_recommendations', JSON.stringify({
          products: recommendedProducts.value,
          show: showProductRecommendations.value
        }))
      } catch (error) {
        console.error('대화 기록 저장 실패:', error)
      }
    }

    // 챗봇 대화 기록 변경 시 저장
    watch(chatMessages, saveChatHistory, { deep: true })
    watch(userInfo, saveChatHistory, { deep: true })
    watch(recommendedProducts, saveChatHistory, { deep: true })
    watch(showProductRecommendations, saveChatHistory)

    // 추천 상품 상세보기
    const viewProductDetail = async (product) => {
      try {
        // 챗봇만 닫기 (추천 상품 상태는 유지)
        isChatbotOpen.value = false;
        
        // 상품 상세 페이지로 이동
        const routeName = product.type === 'deposit' ? 'depositDetail' : 'savingDetail';
        await router.push({
          name: routeName,
          params: { productCode: product.code },
          state: { product }
        });
      } catch (error) {
        console.error('상품 상세 페이지 이동 중 오류:', error);
        // 에러 발생 시 챗봇 상태 복구
        isChatbotOpen.value = true;
      }
    }

    // 추천 상품 목록 닫기
    const closeRecommendations = () => {
      showProductRecommendations.value = false;
      // recommendedProducts는 유지
    }

    // 챗봇 플로팅 창 열기
    const openChatbot = () => {
      isChatbotOpen.value = true;
      adjustChatbotPosition();
      
      setTimeout(() => {
        if (chatInputRef.value) {
          chatInputRef.value.focus();
        }
        scrollToBottom();
      }, 100);
    }
    
    const adjustChatbotPosition = () => {
      const viewportHeight = window.innerHeight
      const viewportWidth = window.innerWidth
      
      if (viewportWidth <= 768) {
        return
      }
      
      const chatbotHeight = Math.min(550, viewportHeight - 200)
      const minBottomSpace = 180
      
      if (chatbotHeight + minBottomSpace > viewportHeight) {
        document.documentElement.style.setProperty('--chatbot-bottom', '20px')
      } else {
        document.documentElement.style.setProperty('--chatbot-bottom', '180px')
      }
    }

    // 챗봇 플로팅 창 닫기
    const closeChatbot = () => {
      isChatbotOpen.value = false;
      // 추천 상품 상태는 유지
    }

    // 메시지 전송 (특정 상품 타입 추천 기능 포함)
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
        const recommendKeywords = [
          // 🔹 금융 상품 유형
          '예금', '적금', '저축', '대출', '보험', '연금', '펀드', '청약', 'ISA', '신용대출', '주택청약',
          '정기예금', '자유적금', '적립식펀드', '변액보험', '비과세 저축', '퇴직연금', '개인연금', '연금저축',

          // 🔹 투자 관련
          '투자', '투자상품', '재테크', '자산관리', '목돈', '분산투자', 'ETF', 'ELF', 'ELS', '국내주식', '해외주식',
          '주식투자', '채권', '선물', '옵션', '파생상품', '인덱스펀드', 'TDF', '달러투자', '외화예금',

          // 🔹 금리·이자 관련
          '금리', '이율', '이자율', '수익률', '이자', '복리', '단리', '연이율', '최고금리', '기준금리',

          // 🔹 조건 관련 표현
          '높은 금리', '이자 많이 주는', '안전한', '단기 상품', '장기 상품', '비과세', '고수익', '리스크 적은', '단기 수익',

          // 🔹 금융 기관 관련
          '은행', '저축은행', '카카오뱅크', '토스뱅크', '신한은행', '국민은행', '우리은행', '농협', '하나은행', '기업은행', '수협',

          // 🔹 목적형 표현
          '목돈 굴리기', '월급 관리', '사회초년생', '노후 준비', '단기 투자', '장기 투자', '20대 재테크', '직장인 투자', 
          '안정적인 자산운용', '비상금 마련', '결혼 자금', '내 집 마련',

          // 🔹 부동산 관련 금융상품/투자
          '부동산 투자', '부동산 상품', '부동산 펀드', '부동산 금융', '부동산 재테크', 
          '리츠', '상가 투자', '건물 투자', '부동산 자산관리', '공모 리츠', '오피스텔 투자',

          // 🔹 종합 추천 표현 및 자연어 확장
          '금융상품 추천', '뭐가 좋아', '추천해줘', '추천해주세요', '어떤 게 나아', '어떤 상품이 유리해', '좋은 상품 있어?',
          '이율 높은 거 뭐 있어?', '안정적인 상품 알려줘', '초보자한테 괜찮은 금융상품', '은행 상품 뭐 추천해?'
        ]




        const isProductRecommendationRequest = recommendKeywords.some(keyword => 
          userMessage.includes(keyword)
        )

        if (isProductRecommendationRequest) {
          // 특정 상품 타입 감지
          let preferredProductType = null
          if (userMessage.includes('예금')) {
            preferredProductType = 'deposit'
          } else if (userMessage.includes('적금')) {
            preferredProductType = 'saving'
          }

          // 백엔드 금융상품 추천 API 호출
          const headers = {
            'Content-Type': 'application/json'
          }
          
          if (authStore.isAuthenticated && authStore.accessToken) {
            headers['Authorization'] = `Bearer ${authStore.accessToken}`
          }
          
          const response = await axios.post('http://127.0.0.1:8000/finance/chatbot/recommend/', {
            message: userMessage,
            user_info: userInfo.value,
            conversation_history: chatMessages.value.slice(-10),
            preferred_product_type: preferredProductType  // 선호 상품 타입 추가
          }, { headers })

          const data = response.data
          const botResponse = data.response || data.error || '응답을 받을 수 없습니다.'
          
          chatMessages.value.push({
            type: 'bot',
            text: botResponse,
            timestamp: new Date()
          })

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
                3. 맞춤형 금융상품 추천이 필요하다면 "금융상품 추천해줘", "예금 추천", "적금 추천"이라고 말해달라고 안내해주세요.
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
          
          chatMessages.value.push({
            type: 'bot',
            text: botResponse,
            timestamp: new Date()
          })
        }

      } catch (error) {
        console.error('챗봇 응답 오류:', error)
        
        let errorMessage = '죄송합니다. 현재 서비스에 일시적인 문제가 발생했습니다. 잠시 후 다시 시도해주세요. 🙏'
        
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
        setTimeout(() => {
          if (chatInputRef.value) {
            chatInputRef.value.focus()
          }
        }, 100)
      }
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

    // 컴포넌트가 마운트될 때 이벤트 리스너 등록
    onMounted(() => {
      loadChatHistory();
      window.addEventListener('resize', adjustChatbotPosition);
    })
    
    onUnmounted(() => {
      window.removeEventListener('resize', adjustChatbotPosition);
    })

    return {
      isChatbotOpen,
      chatMessages,
      chatInput,
      isTyping,
      messagesContainer,
      chatInputRef,
      userInfo,
      recommendedProducts,
      showProductRecommendations,
      openChatbot,
      closeChatbot,
      sendMessage,
      viewProductDetail,
      closeRecommendations,
      formatMessageTime,
      scrollToBottom,
      chatbotImg
    }
  }
}
</script>

<style scoped>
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
  text-decoration: none;
  display: block;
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
    font-size: 0.8rem;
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