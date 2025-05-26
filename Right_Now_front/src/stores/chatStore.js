import { defineStore } from 'pinia'
import axios from 'axios'

// 백엔드 서버 기본 URL 설정
const BASE_URL = 'http://127.0.0.1:8000'

// 웹 스크래핑 대상 URL
const URLS = {
  GOLD: 'https://finance.naver.com/marketindex/goldDetail.naver',
  STOCK: 'https://finance.naver.com/item/main.naver',
  REALESTATE: 'https://land.naver.com/news/headline.naver'
}

// 주요 종목 코드
const STOCK_CODES = {
  '삼성전자': '005930',
  'SK하이닉스': '000660',
  '네이버': '035420',
  '카카오': '035720',
  'LG전자': '066570',
  '현대차': '005380',
  '기아': '000270',
  '포스코': '005490',
  '셀트리온': '068270',
  '삼성바이오로직스': '207940'
}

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
        // 구체적인 카테고리 반환
        if (webSearchCategories.귀금속.some(k => query.includes(k))) return 'gold'
        if (webSearchCategories.주식.some(k => query.includes(k))) return 'stock'
        if (webSearchCategories.부동산.some(k => query.includes(k))) return 'realestate'
      }

      // 3. 기본값: 일반 금융 질문으로 처리
      return 'general'
    },

    // 웹 스크래핑을 통한 금융 정보 검색
    async searchFinanceInfo(query, type) {
      try {
        let searchResult = ''
        const headers = {
          'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

        switch (type) {
          case 'gold':
            const goldResponse = await axios.get(URLS.GOLD, { headers })
            const goldData = this.extractGoldInfo(goldResponse.data)
            searchResult = `현재 금 시세: ${goldData.price}\n변동: ${goldData.change}`
            break

          case 'stock':
            const stockName = this.extractStockName(query)
            const stockCode = STOCK_CODES[stockName]
            if (stockCode) {
              const stockResponse = await axios.get(`${URLS.STOCK}?code=${stockCode}`, { headers })
              const stockData = this.extractStockInfo(stockResponse.data)
              searchResult = `${stockName} 주가 정보:\n현재가: ${stockData.price}\n전일대비: ${stockData.change}`
            }
            break

          case 'realestate':
            const realestateResponse = await axios.get(URLS.REALESTATE, { headers })
            const newsData = this.extractRealEstateNews(realestateResponse.data)
            searchResult = `부동산 시장 동향:\n${newsData}`
            break
        }

        return searchResult
      } catch (error) {
        console.error('금융 정보 검색 중 오류:', error)
        throw new Error('금융 정보를 가져오는데 실패했습니다.')
      }
    },

    // HTML에서 정보 추출 함수들
    extractGoldInfo(html) {
      const parser = new DOMParser()
      const doc = parser.parseFromString(html, 'text/html')
      return {
        price: doc.querySelector('div.head_info > span.value')?.textContent?.trim() || '정보 없음',
        change: doc.querySelector('div.head_info > span.change')?.textContent?.trim() || '정보 없음'
      }
    },

    extractStockInfo(html) {
      const parser = new DOMParser()
      const doc = parser.parseFromString(html, 'text/html')
      return {
        price: doc.querySelector('div.rate_info > div.today > p.no_today > em > span.blind')?.textContent?.trim() || '정보 없음',
        change: doc.querySelector('div.rate_info > div.today > p.no_exday > em > span.blind')?.textContent?.trim() || '정보 없음'
      }
    },

    extractRealEstateNews(html) {
      const parser = new DOMParser()
      const doc = parser.parseFromString(html, 'text/html')
      const newsItems = Array.from(doc.querySelectorAll('ul.headline_list > li')).slice(0, 3)
      return newsItems
        .map(item => item.querySelector('dl > dt > a')?.textContent?.trim())
        .filter(Boolean)
        .map(text => `- ${text}`)
        .join('\n')
    },

    extractStockName(query) {
      return Object.keys(STOCK_CODES).find(name => query.includes(name)) || '삼성전자'
    },

    // OpenAI API를 통한 응답 생성
    async generateResponse(query, searchResult) {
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
          model: 'gpt-3.5-turbo',
          messages: [
            {
              role: 'system',
              content: `당신은 금융 분야에 특화된 챗봇입니다. 
              현재 시각은 ${currentTime}입니다.
              
              검색된 정보를 바탕으로 다음 지침에 따라 답변해주세요:
              1. 정보의 출처와 시점을 반드시 명시
              2. 투자 조언이나 확정적 표현은 피할 것
              3. 객관적 사실만을 전달
              4. 친근하고 이해하기 쉬운 한국어로 답변`
            },
            {
              role: 'user',
              content: `질문: ${query}\n\n검색된 정보: ${searchResult}`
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
        switch (queryType) {
          case 'recommendation':
            response = await this.handleRecommendation(message)
            break
          
          case 'gold':
          case 'stock':
          case 'realestate':
            const searchResult = await this.searchFinanceInfo(message, queryType)
            response = await this.generateResponse(message, searchResult)
            break
          
          case 'general':
            response = await this.generateResponse(message, '')
            break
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