import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'

// axios 기본 설정
const API_URL = 'http://localhost:8000'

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
  const isInitialized = ref(false) // 초기화 완료 여부

  // 계산된 속성
  const isAuthenticated = computed(() => {
    // 아직 초기화되지 않았다면 토큰만으로 판단
    if (!isInitialized.value && accessToken.value) {
      return true
    }
    // 초기화 완료 후에는 토큰과 사용자 정보 둘 다 필요
    return !!accessToken.value && !!user.value
  })
  const username = computed(() => user.value?.username || '')
  
  // 표시용 이름 (로그인 방식에 따라 다르게 표시)
  const displayName = computed(() => {
    if (!user.value?.username) return ''
    
    // 구글 로그인인지 확인 (username이 이메일 형태인 경우)
    if (user.value.username.includes('@')) {
      // 구글 로그인: @gmail.com을 뺀 앞부분만 표시
      return user.value.username.split('@')[0]
    } else {
      // 일반 로그인: username 그대로 표시 (예: buriburi)
      return user.value.username
    }
  })

  // 구글 로그인 사용자인지 확인
  const isGoogleUser = computed(() => {
    if (!user.value?.username || !user.value?.email) return false
    
    let expectedUsername = ''
    if (user.value.email.endsWith('@gmail.com')) {
      expectedUsername = user.value.email.replace('@gmail.com', '')
    } else {
      expectedUsername = user.value.email.split('@')[0]
    }
    
    // 소셜 로그인으로 생성된 계정인지 확인
    return (
      user.value.username === user.value.email ||  // 이전 방식 (이메일 전체)
      user.value.username === expectedUsername ||    // 새 방식 (이메일 앞부분)
      user.value.username.startsWith(expectedUsername)  // 중복 처리된 경우
    )
  })

  // 토큰 검증 및 사용자 정보 복원
  const validateTokenAndRestoreUser = async () => {
    if (!accessToken.value) return false
    
    try {
      setAuthHeaders(accessToken.value)
      const response = await api.get('/accounts/profile/')
      user.value = response.data
      console.log('토큰 검증 성공:', response.data)
      return true
    } catch (error) {
      console.error('토큰 검증 실패:', error.response?.status, error.response?.data || error.message)
      // 네트워크 오류가 아닌 인증 오류인 경우에만 토큰 제거
      if (error.response?.status === 401 || error.response?.status === 403) {
        console.log('인증 토큰이 유효하지 않음. 토큰을 제거합니다.')
        clearTokens()
      }
      return false
    }
  }

  // 회원가입
  const register = async (userData) => {
    try {
      isLoading.value = true
      
      // 회원가입 데이터 정리
      const { password_confirm, ...registerData } = userData
      
      // 데이터 타입 변환 및 정리
      if (registerData.age === '' || registerData.age === null || registerData.age === undefined) {
        registerData.age = null
      } else {
        registerData.age = parseInt(registerData.age) || null
      }
      
      if (registerData.current_assets === '' || registerData.current_assets === null || registerData.current_assets === undefined) {
        registerData.current_assets = null
      } else {
        registerData.current_assets = parseInt(registerData.current_assets) || null
      }
      
      if (registerData.salary === '' || registerData.salary === null || registerData.salary === undefined) {
        registerData.salary = null
      } else {
        registerData.salary = parseInt(registerData.salary) || null
      }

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
      console.error('Error response:', error.response?.data)
      return {
        success: false,
        message: error.response?.data?.message || error.response?.data?.detail || '회원가입 중 오류가 발생했습니다.',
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
      
      // 2단계 인증이 필요한 경우
      if (response.data.requires_verification) {
        return {
          success: true,
          requires_verification: true,
          user_id: response.data.user_id,
          email: response.data.email,
          message: response.data.message
        }
      }
      
      // 바로 로그인 성공하는 경우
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
        message: error.response?.data?.error || error.response?.data?.message || '비밀번호 변경 중 오류가 발생했습니다.',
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
      return {
        success: true,
        user: response.data
      }
    } catch (error) {
      return {
        success: false,
        message: error.response?.data?.message || '프로필 조회 중 오류가 발생했습니다.'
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

  // 인증 상태 초기화
  const initializeAuth = async () => {
    try {
      if (accessToken.value) {
        const isValid = await validateTokenAndRestoreUser()
        if (!isValid) {
          clearTokens()
        }
      }
    } catch (error) {
      console.error('인증 초기화 중 오류 발생:', error)
      // 오류 발생 시 토큰 정리
      clearTokens()
    } finally {
      isInitialized.value = true
    }
  }

  return {
    user,
    accessToken,
    refreshToken,
    isLoading,
    isAuthenticated,
    username,
    displayName,
    isGoogleUser,
    register,
    login,
    logout,
    changePassword,
    fetchUserProfile,
    updateProfile,
    initializeAuth,
    setTokens
  }
}) 