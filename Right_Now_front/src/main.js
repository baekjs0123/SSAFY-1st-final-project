import { createApp } from 'vue'
import { createPinia } from 'pinia'
import piniaPluginPersistedstate from 'pinia-plugin-persistedstate'
import axios from 'axios'

import App from './App.vue'
import router from './router'
import { useAuthStore } from './stores/authStore'
import { installNotifications } from './utils/notifications.js'

const pinia = createPinia()
pinia.use(piniaPluginPersistedstate)

// axios 기본 설정
axios.defaults.baseURL = 'http://localhost:8000'; // Django 서버 주소

const app = createApp(App)

app.use(pinia)
app.use(router)

// 알림 시스템 설치
installNotifications(app)

// 앱 초기화 시 인증 상태 복원
const initializeApp = async () => {
  const authStore = useAuthStore()
  await authStore.initializeAuth()
  app.mount('#app')
}

initializeApp()
