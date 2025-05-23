import { createApp } from 'vue'
import { createPinia } from 'pinia'
import piniaPluginPersistedstate from 'pinia-plugin-persistedstate'
import axios from 'axios'

import App from './App.vue'
import router from './router'

const pinia = createPinia()
pinia.use(piniaPluginPersistedstate)

// axios 기본 설정
axios.defaults.baseURL = 'http://localhost:8000'; // Django 서버 주소

const app = createApp(App)

app.use(pinia)
app.use(router)

app.mount('#app')
