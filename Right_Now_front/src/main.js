import { createApp } from 'vue'
import { createPinia } from 'pinia'
import axios from 'axios'
import App from './App.vue'
import router from './router'

// axios 기본 설정
axios.defaults.baseURL = 'http://localhost:8000'
axios.defaults.withCredentials = true
axios.defaults.xsrfCookieName = 'csrftoken'
axios.defaults.xsrfHeaderName = 'X-CSRFToken'

// axios 인터셉터 설정
axios.interceptors.response.use(
  response => response,
  async error => {
    if (error.response?.status === 401) {
      console.log('Token expired, attempting refresh...')
      // 토큰 갱신 로직
    }
    return Promise.reject(error)
  }
)

const app = createApp(App)
app.use(createPinia())
app.use(router)
app.mount('#app')