<script setup>
import { RouterView, useRoute } from 'vue-router'
import { onMounted, ref, computed } from 'vue'
import NavBar from './components/NavBar.vue'
import Footer from './components/Footer.vue'
import GlobalChatbot from './components/GlobalChatbot.vue'
import NotificationSystem from './components/NotificationSystem.vue'
import ConfirmDialog, { setConfirmDialogInstance } from './components/ConfirmDialog.vue'

const confirmDialog = ref(null)
const route = useRoute()

// Footer를 숨길 페이지들 정의
const hideFooterPages = ['login', 'register', 'profile']

// 현재 페이지에서 Footer를 보여줄지 결정
const showFooter = computed(() => {
  return !hideFooterPages.includes(route.name)
})

onMounted(() => {
  // ConfirmDialog 인스턴스를 전역에서 사용할 수 있도록 설정
  if (confirmDialog.value) {
    setConfirmDialogInstance(confirmDialog.value)
  }
})
</script>

<template>
  <div class="app-container">
    <NavBar />
    <main>
      <RouterView />
    </main>
    
    <!-- Footer 컴포넌트 (특정 페이지에서만 표시) -->
    <Footer v-if="showFooter" />
    
    <!-- 글로벌 챗봇 컴포넌트 -->
    <GlobalChatbot />
    
    <!-- 알림 시스템 -->
    <NotificationSystem />
    <ConfirmDialog ref="confirmDialog" />
  </div>
</template>

<style>
:root {
  --hue1: 240;
  --hue2: 200;
  --primary: #6366f1;
  --primary-dark: #4f46e5;
  --secondary: #06b6d4;
  --accent: #a855f7;
  --dark-bg: #111827;
  --darker-bg: #030712;
  --text-primary: #f3f4f6;
  --text-secondary: #9ca3af;
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Noto Sans KR', Arial, sans-serif;
  line-height: 1.6;
  color: var(--text-primary);
  background-color: var(--darker-bg);
  background-image: radial-gradient(
    circle at 50% 50%, 
    rgba(99, 102, 241, 0.08), 
    rgba(17, 24, 39, 0.95)
  );
  background-size: 100% 100%;
  background-position: center;
  background-attachment: fixed;
}

.app-container {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  position: relative;
}

.app-container::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 150px;
  background: linear-gradient(
    to bottom,
    rgba(99, 102, 241, 0.05), 
    transparent
  );
  pointer-events: none;
}

main {
  flex: 1;
  padding: 20px;
  margin-top: 70px; /* 네비게이션 바 높이만큼 여백 추가 */
  min-height: calc(100vh - 70px); /* 최소 높이 보장 */
}

/* 기존 navbar 스타일 제거 (NavBar.vue에서 관리) */
</style>
