import { defineStore } from 'pinia'
import axios from 'axios'

// 백엔드 서버 기본 URL 설정
const BASE_URL = 'http://127.0.0.1:8000'

export const useChatStore = defineStore('chat', {
  state: () => ({
    messages: [],
    isLoading: false,
    error: null
  }),

  actions: {
    // 질문 유형을 분류하는 함수
    classifyQuery(query) {
      // 금융상품 추천 키워드와 상품 조합
      const recommendationKeywords = ['추천', '알려줘', '뭐가 좋아', '어떤게 좋아']
      const productTypes = ['예금', '적금', '보험', '대출', '펀드', '금융상품', '저축']

      // 1. 금융상품 추천 여부 확인
      const hasRecommendKeyword = recommendationKeywords.some(keyword => query.includes(keyword))
      const hasProductType = productTypes.some(type => query.includes(type))
      
      if (hasRecommendKeyword && hasProductType) {
        return 'recommendation'
      }

      // 2. 기본값: 일반 금융 질문으로 처리
      return 'general'
    },

    // OpenAI API를 통한 응답 생성
    async generateResponse(query) {
      try {
        if (!import.meta.env.VITE_OPENAI_API_KEY) {
          throw new Error('OpenAI API 키가 설정되지 않았습니다.')
        }

        const currentTime = new Date().toLocaleString('ko-KR', {
          year: 'numeric',
          month: 'long',
          day: 'numeric',
          hour: 'numeric',
          minute: 'numeric'
        })

        const response = await axios.post('https://api.openai.com/v1/chat/completions', {
          model: 'gpt-4o-mini',
          messages: [
            {
              role: 'system',
              content: `당신은 금융 분야에 특화된 챗봇입니다. 
              현재 시각은 ${currentTime}입니다.
              
              다음 지침에 따라 답변해주세요:
              1. 투자 조언이나 확정적 표현은 피할 것
              2. 객관적 사실만을 전달
              3. 친근하고 이해하기 쉬운 한국어로 답변`
            },
            {
              role: 'user',
              content: query
            }
          ],
          temperature: 0.7,
          max_tokens: 500
        }, {
          headers: {
            'Authorization': `Bearer ${import.meta.env.VITE_OPENAI_API_KEY}`,
            'Content-Type': 'application/json'
          }
        })

        return response.data.choices[0].message.content.trim()
      } catch (error) {
        console.error('OpenAI API 호출 중 오류:', error)
        throw new Error('답변 생성에 실패했습니다.')
      }
    },

    // 기존 DB 기반 금융상품 추천 처리
    async handleRecommendation(query) {
      try {
        const response = await axios.post(`${BASE_URL}/finance/chatbot/recommend/`, { 
          message: query,
          user_info: {}
        })
        return response.data.response
      } catch (error) {
        console.error('추천 처리 중 오류:', error)
        throw new Error('금융상품 추천에 실패했습니다.')
      }
    },

    // 메시지 전송 및 처리
    async sendMessage(message) {
      try {
        // 사용자 메시지 추가
        this.messages.push({
          type: 'user',
          content: message,
          timestamp: new Date()
        })

        this.isLoading = true
        this.error = null

        // 질문 유형 분류
        const queryType = this.classifyQuery(message)
        let response

        // 질문 유형에 따른 처리
        if (queryType === 'recommendation') {
          response = await this.handleRecommendation(message)
        } else {
          response = await this.generateResponse(message)
        }

        // 챗봇 응답 추가
        this.messages.push({
          type: 'bot',
          content: response,
          timestamp: new Date()
        })

      } catch (error) {
        console.error('메시지 전송 중 오류:', error)
        
        const errorMessage = error.response?.data?.error || error.message || 
          '죄송합니다. 답변을 생성하는데 문제가 발생했습니다.'
        
        this.messages.push({
          type: 'error',
          content: errorMessage,
          timestamp: new Date()
        })
        
        this.error = errorMessage
      } finally {
        this.isLoading = false
      }
    }
  }
}) 