import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'

const API_BASE_URL = 'http://127.0.0.1:8000/api/stock-recommendations'

export const useStockStore = defineStore('stock', () => {
  // State
  const subscriptionStatus = ref(null)
  const searchResults = ref([])
  const selectedStock = ref(null)
  const currentQuote = ref(null)
  const recommendations = ref([])
  const loading = ref(false)
  const error = ref('')

  // Getters
  const isSubscribed = computed(() => {
    return subscriptionStatus.value?.is_subscribed || false
  })

  const apiCallsRemaining = computed(() => {
    return subscriptionStatus.value?.api_calls_remaining || 0
  })

  // Actions
  const setAuthToken = (token) => {
    if (token) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`
    } else {
      delete axios.defaults.headers.common['Authorization']
    }
  }

  const checkSubscriptionStatus = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/subscription/status/`)
      subscriptionStatus.value = response.data
      return response.data
    } catch (err) {
      console.error('구독 상태 확인 실패:', err)
      // 기본 구독 상태로 설정
      const defaultStatus = {
        is_subscribed: true,
        subscription_type: 'free',
        api_calls_remaining: 100,
        api_calls_limit: 100,
        expires_at: null
      }
      subscriptionStatus.value = defaultStatus
      return defaultStatus
    }
  }

  const searchStocks = async (query) => {
    try {
      loading.value = true
      error.value = ''
      
      const response = await axios.get(`${API_BASE_URL}/search/`, {
        params: { query }
      })
      
      searchResults.value = response.data.results
      return response.data.results
    } catch (err) {
      const errorMessage = err.response?.data?.message || '주식 검색 중 오류가 발생했습니다.'
      error.value = errorMessage
      throw new Error(errorMessage)
    } finally {
      loading.value = false
    }
  }

  const getStockQuote = async (symbol) => {
    try {
      loading.value = true
      const response = await axios.get(`${API_BASE_URL}/quote/${symbol}/`)
      currentQuote.value = response.data
      return response.data
    } catch (err) {
      const errorMessage = err.response?.data?.message || '주식 시세 조회 중 오류가 발생했습니다.'
      error.value = errorMessage
      throw new Error(errorMessage)
    } finally {
      loading.value = false
    }
  }

  const getStockCandles = async (symbol, resolution = 'D', days = 30) => {
    try {
      loading.value = true
      const response = await axios.get(`${API_BASE_URL}/candles/${symbol}/`, {
        params: { resolution, days }
      })
      return response.data.candles
    } catch (err) {
      const errorMessage = err.response?.data?.message || '캔들 데이터 조회 중 오류가 발생했습니다.'
      error.value = errorMessage
      throw new Error(errorMessage)
    } finally {
      loading.value = false
    }
  }

  const getRecommendation = async (symbol, userProfile) => {
    try {
      loading.value = true
      error.value = ''

      // 구독 상태 확인 (실패해도 계속 진행)
      try {
        if (!isSubscribed.value) {
          await checkSubscriptionStatus()
        }
      } catch (err) {
        console.warn('구독 상태 확인 실패, 기본 서비스로 진행:', err.message)
      }

      const response = await axios.post(`${API_BASE_URL}/recommendations/`, {
        symbol,
        user_profile: userProfile
      })

      const recommendation = response.data
      recommendations.value.unshift(recommendation)
      
      // 구독 상태 업데이트 (API 호출 횟수 반영, 실패해도 무시)
      try {
        await checkSubscriptionStatus()
      } catch (err) {
        console.warn('구독 상태 업데이트 실패:', err.message)
      }
      
      return recommendation
    } catch (err) {
      let errorMessage = '추천을 받는 중 오류가 발생했습니다.'
      
      if (err.response?.status === 403) {
        const errorData = err.response.data
        if (errorData.error === 'no_subscription') {
          errorMessage = '주식 추천 서비스 구독이 필요합니다.'
        } else if (errorData.error === 'api_limit_exceeded') {
          errorMessage = `월간 API 호출 한도를 초과했습니다. (${errorData.subscription_status?.api_calls_limit}회)`
        } else if (errorData.error === 'subscription_expired') {
          errorMessage = '구독이 만료되었습니다. 구독을 갱신해주세요.'
        }
      } else if (err.response?.data?.message) {
        errorMessage = err.response.data.message
      }
      
      error.value = errorMessage
      throw new Error(errorMessage)
    } finally {
      loading.value = false
    }
  }

  const getRecommendationHistory = async (filters = {}) => {
    try {
      loading.value = true
      const response = await axios.get(`${API_BASE_URL}/recommendations/`, {
        params: filters
      })
      recommendations.value = response.data.recommendations
      return response.data.recommendations
    } catch (err) {
      const errorMessage = err.response?.data?.message || '추천 이력 조회 중 오류가 발생했습니다.'
      error.value = errorMessage
      throw new Error(errorMessage)
    } finally {
      loading.value = false
    }
  }

  const updateSubscription = async (subscriptionData) => {
    try {
      loading.value = true
      const response = await axios.patch(`${API_BASE_URL}/subscription/`, subscriptionData)
      subscriptionStatus.value = { ...subscriptionStatus.value, ...response.data }
      return response.data
    } catch (err) {
      const errorMessage = err.response?.data?.message || '구독 정보 업데이트 중 오류가 발생했습니다.'
      error.value = errorMessage
      throw new Error(errorMessage)
    } finally {
      loading.value = false
    }
  }

  const clearError = () => {
    error.value = ''
  }

  const clearSearchResults = () => {
    searchResults.value = []
  }

  const setSelectedStock = (stock) => {
    selectedStock.value = stock
  }

  // 초기화 함수
  const initialize = async (token) => {
    if (token) {
      setAuthToken(token)
    }
    // 토큰이 있든 없든 구독 상태 확인 시도
    try {
      await checkSubscriptionStatus()
    } catch (err) {
      console.warn('초기 구독 상태 확인 실패:', err.message)
    }
  }

  return {
    // State
    subscriptionStatus,
    searchResults,
    selectedStock,
    currentQuote,
    recommendations,
    loading,
    error,
    
    // Getters
    isSubscribed,
    apiCallsRemaining,
    
    // Actions
    setAuthToken,
    checkSubscriptionStatus,
    searchStocks,
    getStockQuote,
    getStockCandles,
    getRecommendation,
    getRecommendationHistory,
    updateSubscription,
    clearError,
    clearSearchResults,
    setSelectedStock,
    initialize
  }
}) 