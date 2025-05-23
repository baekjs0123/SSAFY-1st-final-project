import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'

// axios 기본 설정
const API_URL = 'http://127.0.0.1:8000'

// axios 인스턴스 생성
const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json'
  }
})

export const useAuthStore = defineStore('auth', () => {
  // 상태
  const user = ref(null)
  const accessToken = ref(localStorage.getItem('access_token'))
  const refreshToken = ref(localStorage.getItem('refresh_token'))
  const isLoading = ref(false)

  // 계산된 속성
  const isAuthenticated = computed(() => !!accessToken.value && !!user.value)
  const username = computed(() => user.value?.username || '')

  // 회원가입
  const register = async (userData) => {
    try {
      isLoading.value = true
      
      // 회원가입 데이터 정리
      const { password_confirm, ...registerData } = userData
      
      // 빈 문자열을 null로 변환
      if (registerData.age === '') registerData.age = null
      if (registerData.current_assets === '') registerData.current_assets = null
      if (registerData.salary === '') registerData.salary = null

      console.log('Sending registration data:', registerData)
      const response = await api.post('/accounts/register/', registerData)
      console.log('Registration response:', response.data)
      
      if (response.data.tokens) {
        setTokens(response.data.tokens.access, response.data.tokens.refresh)
        user.value = response.data.user
      }
      
      return {
        success: true,
        message: response.data.message || '회원가입이 완료되었습니다.',
        user: response.data.user
      }
    } catch (error) {
      console.error('Registration error:', error)
      return {
        success: false,
        message: error.response?.data?.message || '회원가입 중 오류가 발생했습니다.',
        errors: error.response?.data || {}
      }
    } finally {
      isLoading.value = false
    }
  }

  // 로그인
  const login = async (credentials) => {
    try {
      isLoading.value = true
      console.log('Sending login data:', credentials)
      const response = await api.post('/accounts/login/', credentials)
      console.log('Login response:', response.data)
      
      if (response.data.tokens) {
        setTokens(response.data.tokens.access, response.data.tokens.refresh)
        user.value = response.data.user
      }
      
      return {
        success: true,
        message: response.data.message || '로그인 되었습니다.',
        user: response.data.user
      }
    } catch (error) {
      console.error('Login error:', error)
      return {
        success: false,
        message: error.response?.data?.non_field_errors?.[0] || '로그인 중 오류가 발생했습니다.',
        errors: error.response?.data || {}
      }
    } finally {
      isLoading.value = false
    }
  }

  // 토큰을 헤더에 설정
  const setAuthHeaders = (token) => {
    if (token) {
      api.defaults.headers.common['Authorization'] = `Bearer ${token}`
    } else {
      delete api.defaults.headers.common['Authorization']
    }
  }

  // 토큰 저장
  const setTokens = (access, refresh) => {
    accessToken.value = access
    refreshToken.value = refresh
    localStorage.setItem('access_token', access)
    localStorage.setItem('refresh_token', refresh)
    setAuthHeaders(access)
  }

  // 토큰 제거
  const clearTokens = () => {
    accessToken.value = null
    refreshToken.value = null
    user.value = null
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    setAuthHeaders(null)
  }

  // 로그아웃
  const logout = async () => {
    try {
      if (refreshToken.value) {
        await api.post('/accounts/logout/', {
          refresh_token: refreshToken.value
        })
      }
    } catch (error) {
      console.error('로그아웃 오류:', error)
    } finally {
      clearTokens()
    }
  }

  // 비밀번호 변경
  const changePassword = async (passwordData) => {
    try {
      isLoading.value = true
      const response = await api.post('/accounts/change-password/', passwordData)
      
      return {
        success: true,
        message: response.data.message || '비밀번호가 변경되었습니다.'
      }
    } catch (error) {
      return {
        success: false,
        message: error.response?.data?.message || '비밀번호 변경 중 오류가 발생했습니다.',
        errors: error.response?.data || {}
      }
    } finally {
      isLoading.value = false
    }
  }

  // 사용자 프로필 조회
  const fetchUserProfile = async () => {
    try {
      const response = await api.get('/accounts/profile/')
      user.value = response.data
      return { success: true, user: response.data }
    } catch (error) {
      return {
        success: false,
        message: '프로필 조회 중 오류가 발생했습니다.'
      }
    }
  }

  // 프로필 업데이트
  const updateProfile = async (profileData) => {
    try {
      isLoading.value = true
      const response = await api.put('/accounts/profile/update/', profileData)
      
      user.value = response.data.user
      return {
        success: true,
        message: response.data.message || '프로필이 업데이트되었습니다.',
        user: response.data.user
      }
    } catch (error) {
      return {
        success: false,
        message: error.response?.data?.message || '프로필 업데이트 중 오류가 발생했습니다.',
        errors: error.response?.data || {}
      }
    } finally {
      isLoading.value = false
    }
  }

  // 초기화 시 토큰 설정
  if (accessToken.value) {
    setAuthHeaders(accessToken.value)
  }

  return {
    user,
    accessToken,
    refreshToken,
    isLoading,
    isAuthenticated,
    username,
    register,
    login,
    logout,
    changePassword,
    fetchUserProfile,
    updateProfile,
    setTokens,
    clearTokens
  }
}) 