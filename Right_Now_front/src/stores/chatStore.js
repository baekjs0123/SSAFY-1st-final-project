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

      // 시세/가격 조회 관련 키워드
      const priceKeywords = ['시세', '가격', '얼마', '현재가', '값']
      
      // 웹 검색이 필요한 키워드 (카테고리별)
      const webSearchCategories = {
        귀금속: ['금', '은', '백금', '다이아몬드', '보석'],
        주식: ['주가', '주식', '코스피', '코스닥', '나스닥', '증시', '종목'],
        부동산: ['부동산', '아파트', '전세', '월세', '매매']
      }

      // 1. 금융상품 추천 여부 확인
      const hasRecommendKeyword = recommendationKeywords.some(keyword => query.includes(keyword))
      const hasProductType = productTypes.some(type => query.includes(type))
      
      if (hasRecommendKeyword && hasProductType) {
        return 'recommendation'
      }

      // 2. 시세/가격 조회 또는 웹 검색 카테고리 확인
      const isPriceQuery = priceKeywords.some(keyword => query.includes(keyword))
      const isWebSearchCategory = Object.values(webSearchCategories)
        .flat()
        .some(keyword => query.includes(keyword))

      if (isPriceQuery || isWebSearchCategory) {
        return 'openai'
      }

      // 3. 기본값: 일반 금융 질문으로 처리
      return 'openai'
    },

    // OpenAI API를 통한 일반 금융 질문 처리
    async handleOpenAIQuery(query) {
      try {
        if (!import.meta.env.VITE_OPENAI_API_KEY) {
          throw new Error('OpenAI API 키가 설정되지 않았습니다.')
        }

        const response = await axios.post('https://api.openai.com/v1/chat/completions', {
          model: 'gpt-3.5-turbo',  // 모델명 수정
          messages: [
            {
              role: 'system',
              content: '당신은 금융 분야에 특화된 챗봇입니다. 금/은/주식/부동산/보석 등 실시간 이슈나 트렌드를 설명하듯 쉽게 전달해 주세요.'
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
        if (error.response?.status === 401) {
          throw new Error('OpenAI API 키가 유효하지 않습니다.')
        }
        throw new Error('죄송합니다. 답변 생성에 실패했습니다.')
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
        if (error.response?.status === 404) {
          throw new Error('금융상품 추천 서비스에 연결할 수 없습니다.')
        }
        throw new Error('죄송합니다. 금융상품 추천에 실패했습니다.')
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
        switch (queryType) {
          case 'recommendation':
            response = await this.handleRecommendation(message)
            break
          case 'openai':
            response = await this.handleOpenAIQuery(message)
            break
          default:
            response = await this.handleOpenAIQuery(message)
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