import { describe, it, expect, beforeEach, vi } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useStockStore } from '@/stores/stockStore.js'
import axios from 'axios'

// Mock axios
vi.mock('axios')

describe('Stock Store', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.clearAllMocks()
  })

  describe('초기 상태', () => {
    it('초기값이 올바르게 설정된다', () => {
      const store = useStockStore()
      
      expect(store.subscription).toBeNull()
      expect(store.searchResults).toEqual([])
      expect(store.selectedStock).toBeNull()
      expect(store.currentQuote).toBeNull()
      expect(store.recommendations).toEqual([])
      expect(store.loading).toBe(false)
      expect(store.error).toBeNull()
    })
  })

  describe('fetchSubscriptionStatus', () => {
    it('구독 상태를 성공적으로 가져온다', async () => {
      const store = useStockStore()
      const mockSubscription = {
        subscription_type: 'basic',
        is_active: true,
        api_calls_count: 5,
        api_calls_limit: 100
      }

      axios.get.mockResolvedValueOnce({ data: mockSubscription })
      
      await store.fetchSubscriptionStatus()
      
      expect(store.subscription).toEqual(mockSubscription)
      expect(store.loading).toBe(false)
      expect(store.error).toBeNull()
    })

    it('구독 상태 가져오기 실패시 에러를 설정한다', async () => {
      const store = useStockStore()
      const errorMessage = 'Network Error'
      
      axios.get.mockRejectedValueOnce(new Error(errorMessage))
      
      await store.fetchSubscriptionStatus()
      
      expect(store.subscription).toBeNull()
      expect(store.error).toBe('구독 정보를 불러오는데 실패했습니다.')
      expect(store.loading).toBe(false)
    })
  })

  describe('searchStocks', () => {
    it('주식 검색을 성공적으로 수행한다', async () => {
      const store = useStockStore()
      const mockResults = [
        { symbol: '005930.KS', description: '삼성전자', exchange: 'KRX' },
        { symbol: '000660.KS', description: 'SK하이닉스', exchange: 'KRX' }
      ]

      axios.get.mockResolvedValueOnce({ data: mockResults })
      
      await store.searchStocks('삼성')
      
      expect(store.searchResults).toEqual(mockResults)
      expect(store.loading).toBe(false)
      expect(store.error).toBeNull()
      expect(axios.get).toHaveBeenCalledWith('/api/stock-recommendations/search/', {
        params: { query: '삼성' }
      })
    })

    it('빈 검색어로는 검색하지 않는다', async () => {
      const store = useStockStore()
      
      await store.searchStocks('')
      
      expect(axios.get).not.toHaveBeenCalled()
      expect(store.searchResults).toEqual([])
    })

    it('주식 검색 실패시 에러를 설정한다', async () => {
      const store = useStockStore()
      
      axios.get.mockRejectedValueOnce(new Error('Search failed'))
      
      await store.searchStocks('삼성')
      
      expect(store.searchResults).toEqual([])
      expect(store.error).toBe('주식 검색에 실패했습니다.')
    })
  })

  describe('fetchStockQuote', () => {
    it('주식 시세를 성공적으로 가져온다', async () => {
      const store = useStockStore()
      const mockQuote = {
        symbol: '005930.KS',
        current_price: '50000.0000',
        change: '1000.0000',
        percent_change: '2.0000'
      }

      axios.get.mockResolvedValueOnce({ data: mockQuote })
      
      await store.fetchStockQuote('005930.KS')
      
      expect(store.currentQuote).toEqual(mockQuote)
      expect(store.loading).toBe(false)
      expect(store.error).toBeNull()
    })

    it('주식 시세 가져오기 실패시 에러를 설정한다', async () => {
      const store = useStockStore()
      
      axios.get.mockRejectedValueOnce(new Error('Quote failed'))
      
      await store.fetchStockQuote('INVALID')
      
      expect(store.currentQuote).toBeNull()
      expect(store.error).toBe('주식 시세를 불러오는데 실패했습니다.')
    })
  })

  describe('createRecommendation', () => {
    it('AI 추천을 성공적으로 생성한다', async () => {
      const store = useStockStore()
      const mockRecommendation = {
        id: 1,
        symbol: '005930.KS',
        status: 'completed',
        recommended_buy_price: '47500.0000',
        recommended_sell_price: '55000.0000',
        confidence_score: '0.7500'
      }

      const userProfile = {
        age: 30,
        risk_tolerance: 'medium',
        experience_level: 'beginner'
      }

      axios.post.mockResolvedValueOnce({ data: mockRecommendation })
      
      const result = await store.createRecommendation('005930.KS', userProfile)
      
      expect(result).toEqual(mockRecommendation)
      expect(store.loading).toBe(false)
      expect(store.error).toBeNull()
      expect(axios.post).toHaveBeenCalledWith('/api/stock-recommendations/recommendations/', {
        symbol: '005930.KS',
        user_profile: userProfile
      })
    })

    it('추천 생성 실패시 에러를 설정한다', async () => {
      const store = useStockStore()
      
      axios.post.mockRejectedValueOnce({
        response: { data: { detail: 'API 호출 한도를 초과했습니다.' } }
      })
      
      const result = await store.createRecommendation('005930.KS', {})
      
      expect(result).toBeNull()
      expect(store.error).toBe('API 호출 한도를 초과했습니다.')
    })
  })

  describe('fetchRecommendations', () => {
    it('추천 목록을 성공적으로 가져온다', async () => {
      const store = useStockStore()
      const mockRecommendations = [
        {
          id: 1,
          symbol: '005930.KS',
          status: 'completed',
          requested_at: '2024-01-01T12:00:00Z'
        },
        {
          id: 2,
          symbol: '000660.KS',
          status: 'completed',
          requested_at: '2024-01-01T11:00:00Z'
        }
      ]

      axios.get.mockResolvedValueOnce({ data: mockRecommendations })
      
      await store.fetchRecommendations()
      
      expect(store.recommendations).toEqual(mockRecommendations)
      expect(store.loading).toBe(false)
      expect(store.error).toBeNull()
    })

    it('추천 목록 가져오기 실패시 에러를 설정한다', async () => {
      const store = useStockStore()
      
      axios.get.mockRejectedValueOnce(new Error('Fetch failed'))
      
      await store.fetchRecommendations()
      
      expect(store.recommendations).toEqual([])
      expect(store.error).toBe('추천 목록을 불러오는데 실패했습니다.')
    })
  })

  describe('computed 값들', () => {
    it('hasValidSubscription이 올바르게 계산된다', () => {
      const store = useStockStore()
      
      // 구독이 없는 경우
      expect(store.hasValidSubscription).toBe(false)
      
      // 유효한 구독
      store.subscription = { is_active: true }
      expect(store.hasValidSubscription).toBe(true)
      
      // 비활성 구독
      store.subscription = { is_active: false }
      expect(store.hasValidSubscription).toBe(false)
    })

    it('canMakeApiCall이 올바르게 계산된다', () => {
      const store = useStockStore()
      
      // 구독이 없는 경우
      expect(store.canMakeApiCall).toBe(false)
      
      // 한도 내 호출
      store.subscription = {
        is_active: true,
        api_calls_count: 50,
        api_calls_limit: 100
      }
      expect(store.canMakeApiCall).toBe(true)
      
      // 한도 초과
      store.subscription = {
        is_active: true,
        api_calls_count: 100,
        api_calls_limit: 100
      }
      expect(store.canMakeApiCall).toBe(false)
    })
  })

  describe('액션 로딩 상태', () => {
    it('모든 액션에서 로딩 상태가 올바르게 관리된다', async () => {
      const store = useStockStore()
      
      // 느린 응답을 시뮬레이션
      axios.get.mockImplementationOnce(() => 
        new Promise(resolve => setTimeout(() => resolve({ data: {} }), 100))
      )
      
      const promise = store.fetchSubscriptionStatus()
      
      // 로딩 중
      expect(store.loading).toBe(true)
      
      await promise
      
      // 로딩 완료
      expect(store.loading).toBe(false)
    })
  })

  describe('에러 상태 관리', () => {
    it('clearError가 올바르게 동작한다', () => {
      const store = useStockStore()
      
      store.error = '테스트 에러'
      store.clearError()
      
      expect(store.error).toBeNull()
    })

    it('새로운 액션 시작시 에러가 초기화된다', async () => {
      const store = useStockStore()
      
      store.error = '이전 에러'
      
      axios.get.mockResolvedValueOnce({ data: [] })
      await store.searchStocks('테스트')
      
      expect(store.error).toBeNull()
    })
  })
}) 