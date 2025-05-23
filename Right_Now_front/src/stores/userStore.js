import { defineStore } from 'pinia'

export const useUserStore = defineStore('user', {
  state: () => ({
    user: null,
    tokens: {
      access: null,
      refresh: null
    }
  }),

  getters: {
    isAuthenticated: (state) => !!state.tokens.access,
    getUser: (state) => state.user
  },

  actions: {
    setUser(user) {
      this.user = user
    },

    setTokens(tokens) {
      this.tokens = tokens
      // 토큰을 로컬 스토리지에 저장
      localStorage.setItem('access_token', tokens.access)
      localStorage.setItem('refresh_token', tokens.refresh)
    },

    clearUser() {
      this.user = null
      this.tokens = {
        access: null,
        refresh: null
      }
      // 로컬 스토리지에서 토큰 제거
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
    }
  }
}) 