<template>
  <!-- 배경 요소 -->
  <div class="fixed-bg">
    <div class="bg-blob bg-indigo"></div>
    <div class="bg-blob bg-purple"></div>
    <div class="bg-blob bg-cyan"></div>
    
    <!-- 데코레이션 그리드 라인 -->
    <div class="grid-lines-vertical">
      <div v-for="i in 12" :key="`v-${i}`" class="grid-line"></div>
    </div>
    <div class="grid-lines-horizontal">
      <div v-for="i in 12" :key="`h-${i}`" class="grid-line"></div>
    </div>
  </div>

  <!-- 네비게이션 바 -->
  <nav id="navbar" class="futuristic-navbar" :class="{ 'scrolled': isScrolled }">
    <div class="container">
      <div class="navbar-content">
        <!-- 로고 -->
        <div class="logo-container" @click="goHome">
          <div class="logo-bg">
            <div class="logo-glow"></div>
            <div class="logo-box">
              <div class="logo-inner">
                <div class="logo-text">RN</div>
              </div>
            </div>
          </div>
          <div class="brand-name">Right Now</div>
        </div>

        <!-- 데스크탑 네비게이션 -->
        <div class="nav-links">
          <router-link to="/deposit" class="nav-link">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" d="M2.25 8.25h19.5M2.25 9h19.5m-16.5 5.25h6m-6 2.25h3m-3.75 3h15a2.25 2.25 0 0 0 2.25-2.25V6.75A2.25 2.25 0 0 0 19.5 4.5h-15a2.25 2.25 0 0 0-2.25 2.25v10.5A2.25 2.25 0 0 0 4.5 19.5Z" />
            </svg>
            정기예금
          </router-link>
          <router-link to="/saving" class="nav-link">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" d="M15.75 15.75V18m-7.5-6.75h.008v.008H8.25v-.008Zm0 2.25h.008v.008H8.25V13.5Zm0 2.25h.008v.008H8.25v-.008Zm0 2.25h.008v.008H8.25V18Zm2.498-6.75h.007v.008h-.007v-.008Zm0 2.25h.007v.008h-.007V13.5Zm0 2.25h.007v.008h-.007v-.008Zm0 2.25h.007v.008h-.007V18Zm2.504-6.75h.008v.008h-.008v-.008Zm0 2.25h.008v.008h-.008V13.5Zm0 2.25h.008v.008h-.008v-.008Zm0 2.25h.008v.008h-.008V18Zm2.498-6.75h.008v.008h-.008v-.008Zm0 2.25h.008v.008h-.008V13.5ZM8.25 6h7.5v2.25h-7.5V6ZM12 2.25c-1.892 0-3.758.11-5.593.322C5.307 2.7 4.5 3.65 4.5 4.757V19.5a2.25 2.25 0 0 0 2.25 2.25h10.5a2.25 2.25 0 0 0 2.25-2.25V4.757c0-1.108-.806-2.057-1.907-2.185A48.507 48.507 0 0 0 12 2.25Z" />
            </svg>
            적금
          </router-link>
          <router-link to="/commodity-compare" class="nav-link">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" d="M3 13.125C3 12.504 3.504 12 4.125 12h2.25c.621 0 1.125.504 1.125 1.125v6.75C7.5 20.496 6.996 21 6.375 21h-2.25A1.125 1.125 0 0 1 3 19.875v-6.75ZM9.75 8.625c0-.621.504-1.125 1.125-1.125h2.25c.621 0 1.125.504 1.125 1.125v11.25c0 .621-.504 1.125-1.125 1.125h-2.25a1.125 1.125 0 0 1-1.125-1.125V8.625ZM16.5 4.125c0-.621.504-1.125 1.125-1.125h2.25c.621 0 1.125.504 1.125 1.125v15.75c0 .621-.504 1.125-1.125 1.125h-2.25a1.125 1.125 0 0 1-1.125-1.125V4.125Z" />
            </svg>
            현물 상품 비교
          </router-link>
          <router-link to="/search" class="nav-link">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" d="M21 7.5V18M15 7.5V18M3 16.811V8.69c0-.864.933-1.406 1.683-.977l7.108 4.061a1.125 1.125 0 0 1 0 1.954l-7.108 4.061A1.125 1.125 0 0 1 3 16.811Z" />
            </svg>
            주식정보
          </router-link>
                    <router-link to="/bank-search" class="nav-link">            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">              <path stroke-linecap="round" stroke-linejoin="round" d="M15 10.5a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z" />              <path stroke-linecap="round" stroke-linejoin="round" d="M19.5 10.5c0 7.142-7.5 11.25-7.5 11.25S4.5 17.642 4.5 10.5a7.5 7.5 0 1 1 15 0Z" />            </svg>            은행 찾기          </router-link>          <router-link to="/board" class="nav-link">            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">              <path stroke-linecap="round" stroke-linejoin="round" d="M8.625 12a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0H8.25m4.125 0a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0H12m4.125 0a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0h-.375M21 12c0 4.556-4.03 8.25-9 8.25a9.764 9.764 0 0 1-2.555-.337A5.972 5.972 0 0 1 5.41 20.97a5.969 5.969 0 0 1-.474-.065 4.48 4.48 0 0 0 .978-2.025c.09-.457-.133-.901-.467-1.226C3.93 16.178 3 14.189 3 12c0-4.556 4.03-8.25 9-8.25s9 3.694 9 8.25Z" />            </svg>            커뮤니티          </router-link>
          <template v-if="!authStore.isAuthenticated">
            <div class="btn-container">
              <router-link to="/login" class="auth-btn login-btn">
                로그인
              </router-link>
              <router-link to="/register" class="auth-btn register-btn">
                회원가입
              </router-link>
            </div>
          </template>
          <template v-else>
            <div class="user-menu">
              <span class="welcome-text">{{ authStore.displayName }}님 환영합니다</span>
              <div class="dropdown">
                <button class="dropdown-btn">
                  <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" d="M17.982 18.725A7.488 7.488 0 0012 15.75a7.488 7.488 0 00-5.982 2.975m11.963 0a9 9 0 10-11.963 0m11.963 0A8.966 8.966 0 0112 21a8.966 8.966 0 01-5.982-2.275M15 9.75a3 3 0 11-6 0 3 3 0 016 0z" />
                  </svg>
                </button>
                <div class="dropdown-content">
                  <router-link to="/profile" class="dropdown-item">
                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
                      <path stroke-linecap="round" stroke-linejoin="round" d="M15.75 6a3.75 3.75 0 11-7.5 0 3.75 3.75 0 017.5 0zM4.501 20.118a7.5 7.5 0 0114.998 0A17.933 17.933 0 0112 21.75c-2.676 0-5.216-.584-7.499-1.632z" />
                    </svg>
                    프로필
                  </router-link>
                  <button @click="handlePasswordChange" class="dropdown-item password-change-btn">
                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
                      <path stroke-linecap="round" stroke-linejoin="round" d="M15.75 5.25a3 3 0 013 3m3 0a6 6 0 01-7.029 5.912c-.563-.097-1.159.026-1.563.43L10.5 17.25H8.25v2.25H6v2.25H2.25v-2.818c0-.597.237-1.17.659-1.591l6.499-6.499c.404-.404.527-1 .43-1.563A6 6 0 1121.75 8.25z" />
                    </svg>
                    비밀번호 변경
                  </button>
                  <button @click="handleLogout" class="dropdown-item logout-item">
                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
                      <path stroke-linecap="round" stroke-linejoin="round" d="M15.75 9V5.25A2.25 2.25 0 0013.5 3h-6a2.25 2.25 0 00-2.25 2.25v13.5A2.25 2.25 0 007.5 21h6a2.25 2.25 0 002.25-2.25V15" />
                      <path stroke-linecap="round" stroke-linejoin="round" d="M18.75 12l-3-3m0 0l-3 3m3-3v9" />
                    </svg>
                    로그아웃
                  </button>
                </div>
              </div>
            </div>
          </template>
        </div>

        <!-- 모바일 메뉴 버튼 -->
        <div class="mobile-menu-toggle" @click="toggleMobileMenu">
          <span class="hamburger-line" :class="{ 'active': isMenuOpen }"></span>
          <span class="hamburger-line" :class="{ 'active': isMenuOpen }"></span>
          <span class="hamburger-line" :class="{ 'active': isMenuOpen }"></span>
        </div>
      </div>

      <!-- 모바일 메뉴 -->
      <div class="mobile-menu" :class="{ 'open': isMenuOpen }">
        <router-link to="/deposit" class="mobile-nav-link" @click="closeMobileMenu">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" d="M2.25 8.25h19.5M2.25 9h19.5m-16.5 5.25h6m-6 2.25h3m-3.75 3h15a2.25 2.25 0 0 0 2.25-2.25V6.75A2.25 2.25 0 0 0 19.5 4.5h-15a2.25 2.25 0 0 0-2.25 2.25v10.5A2.25 2.25 0 0 0 4.5 19.5Z" />
          </svg>
          정기예금
        </router-link>
        <router-link to="/saving" class="mobile-nav-link" @click="closeMobileMenu">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" d="M15.75 15.75V18m-7.5-6.75h.008v.008H8.25v-.008Zm0 2.25h.008v.008H8.25V13.5Zm0 2.25h.008v.008H8.25v-.008Zm0 2.25h.008v.008H8.25V18Zm2.498-6.75h.007v.008h-.007v-.008Zm0 2.25h.007v.008h-.007V13.5Zm0 2.25h.007v.008h-.007v-.008Zm0 2.25h.007v.008h-.007V18Zm2.504-6.75h.008v.008h-.008v-.008Zm0 2.25h.008v.008h-.008V13.5Zm0 2.25h.008v.008h-.008v-.008Zm0 2.25h.008v.008h-.008V18Zm2.498-6.75h.008v.008h-.008v-.008Zm0 2.25h.008v.008h-.008V13.5ZM8.25 6h7.5v2.25h-7.5V6ZM12 2.25c-1.892 0-3.758.11-5.593.322C5.307 2.7 4.5 3.65 4.5 4.757V19.5a2.25 2.25 0 0 0 2.25 2.25h10.5a2.25 2.25 0 0 0 2.25-2.25V4.757c0-1.108-.806-2.057-1.907-2.185A48.507 48.507 0 0 0 12 2.25Z" />
          </svg>
          적금
        </router-link>
        <router-link to="/commodity-compare" class="mobile-nav-link" @click="closeMobileMenu">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" d="M3 13.125C3 12.504 3.504 12 4.125 12h2.25c.621 0 1.125.504 1.125 1.125v6.75C7.5 20.496 6.996 21 6.375 21h-2.25A1.125 1.125 0 0 1 3 19.875v-6.75ZM9.75 8.625c0-.621.504-1.125 1.125-1.125h2.25c.621 0 1.125.504 1.125 1.125v11.25c0 .621-.504 1.125-1.125 1.125h-2.25a1.125 1.125 0 0 1-1.125-1.125V8.625ZM16.5 4.125c0-.621.504-1.125 1.125-1.125h2.25c.621 0 1.125.504 1.125 1.125v15.75c0 .621-.504 1.125-1.125 1.125h-2.25a1.125 1.125 0 0 1-1.125-1.125V4.125Z" />
          </svg>
          현물 상품 비교
        </router-link>
        <router-link to="/search" class="mobile-nav-link" @click="closeMobileMenu">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" d="M21 7.5V18M15 7.5V18M3 16.811V8.69c0-.864.933-1.406 1.683-.977l7.108 4.061a1.125 1.125 0 0 1 0 1.954l-7.108 4.061A1.125 1.125 0 0 1 3 16.811Z" />
          </svg>
          주식정보
        </router-link>
                <router-link to="/bank-search" class="mobile-nav-link" @click="closeMobileMenu">          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">            <path stroke-linecap="round" stroke-linejoin="round" d="M15 10.5a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z" />            <path stroke-linecap="round" stroke-linejoin="round" d="M19.5 10.5c0 7.142-7.5 11.25-7.5 11.25S4.5 17.642 4.5 10.5a7.5 7.5 0 1 1 15 0Z" />          </svg>          은행 찾기        </router-link>        <router-link to="/board" class="mobile-nav-link" @click="closeMobileMenu">          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">            <path stroke-linecap="round" stroke-linejoin="round" d="M8.625 12a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0H8.25m4.125 0a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0H12m4.125 0a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm0 0h-.375M21 12c0 4.556-4.03 8.25-9 8.25a9.764 9.764 0 0 1-2.555-.337A5.972 5.972 0 0 1 5.41 20.97a5.969 5.969 0 0 1-.474-.065 4.48 4.48 0 0 0 .978-2.025c.09-.457-.133-.901-.467-1.226C3.93 16.178 3 14.189 3 12c0-4.556 4.03-8.25 9-8.25s9 3.694 9 8.25Z" />          </svg>          커뮤니티        </router-link>
        <button class="mobile-btn" @click="closeMobileMenu">
          <span class="btn-text">시작하기</span>
        </button>
        
        <!-- 모바일 인증 메뉴 -->
        <template v-if="!authStore.isAuthenticated">
          <div class="mobile-auth-buttons">
            <router-link to="/login" class="mobile-auth-btn login-btn" @click="closeMobileMenu">
              로그인
            </router-link>
            <router-link to="/register" class="mobile-auth-btn register-btn" @click="closeMobileMenu">
              회원가입
            </router-link>
          </div>
        </template>
        <template v-else>
          <div class="mobile-user-menu">
            <span class="mobile-welcome-text">{{ authStore.displayName }}님 환영합니다</span>
            <router-link to="/profile" class="mobile-nav-link" @click="closeMobileMenu">
              <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" d="M15.75 6a3.75 3.75 0 11-7.5 0 3.75 3.75 0 017.5 0zM4.501 20.118a7.5 7.5 0 0114.998 0A17.933 17.933 0 0112 21.75c-2.676 0-5.216-.584-7.499-1.632z" />
              </svg>
              프로필
            </router-link>
            <button @click="handlePasswordChangeMobile" class="mobile-nav-link password-change-mobile-btn">
              <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" d="M15.75 5.25a3 3 0 013 3m3 0a6 6 0 01-7.029 5.912c-.563-.097-1.159.026-1.563.43L10.5 17.25H8.25v2.25H6v2.25H2.25v-2.818c0-.597.237-1.17.659-1.591l6.499-6.499c.404-.404.527-1 .43-1.563A6 6 0 1121.75 8.25z" />
                              </svg>
                비밀번호 변경
              </button>
            <button @click="handleLogout" class="mobile-nav-link logout-link">
              <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" d="M15.75 9V5.25A2.25 2.25 0 0013.5 3h-6a2.25 2.25 0 00-2.25 2.25v13.5A2.25 2.25 0 007.5 21h6a2.25 2.25 0 002.25-2.25V15" />
                <path stroke-linecap="round" stroke-linejoin="round" d="M18.75 12l-3-3m0 0l-3 3m3-3v9" />
              </svg>
              로그아웃
            </button>
          </div>
        </template>
      </div>
    </div>
  </nav>
</template>

<script>
import { ref, onMounted, onUnmounted, computed } from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore } from '../stores/authStore';

export default {
  name: 'NavBar',
  setup() {
    const router = useRouter();
    const authStore = useAuthStore();
    const isMenuOpen = ref(false);
    const isScrolled = ref(false);
    
    // Google 로그인 사용자인지 확인
    const isGoogleUser = computed(() => {
      return authStore.user && authStore.user.username === authStore.user.email
    });
    
    const toggleMobileMenu = () => {
      isMenuOpen.value = !isMenuOpen.value;
    };
    
    const closeMobileMenu = () => {
      isMenuOpen.value = false;
    };
    
    const goHome = () => {
      router.push('/');
      closeMobileMenu();
    };

    const handleLogout = async () => {
      if (confirm('로그아웃 하시겠습니까?')) {
        await authStore.logout();
        router.push('/');
      }
    };

    const handlePasswordChange = () => {
      if (isGoogleUser.value) {
        alert('구글 로그인시 비밀번호 변경이 불가능합니다.');
        return;
      }
      router.push('/change-password');
    };

    const handlePasswordChangeMobile = () => {
      if (isGoogleUser.value) {
        alert('구글 로그인시 비밀번호 변경이 불가능합니다.');
        closeMobileMenu();
        return;
      }
      router.push('/change-password');
      closeMobileMenu();
    };
    
    const checkScroll = () => {
      isScrolled.value = window.scrollY > 50;
    };
    
    onMounted(() => {
      window.addEventListener('scroll', checkScroll);
      checkScroll();
    });
    
    onUnmounted(() => {
      window.removeEventListener('scroll', checkScroll);
    });
    
    return {
      isMenuOpen,
      isScrolled,
      authStore,
      isGoogleUser,
      toggleMobileMenu,
      closeMobileMenu,
      goHome,
      handleLogout,
      handlePasswordChange,
      handlePasswordChangeMobile
    };
  }
}
</script>

<style scoped>
:root {
  --primary: #6366f1;       /* 인디고 */
  --primary-dark: #4f46e5;
  --secondary: #06b6d4;     /* 시안 */
  --accent: #a855f7;        /* 퍼플 */
  --dark-bg: #111827;
  --darker-bg: #030712;
  --text-primary: #f3f4f6;
  --text-secondary: #9ca3af;
  --navbar-bg: rgba(17, 24, 39, 0.7);  /* 반투명 네비게이션 배경 */
  --glass-effect: blur(12px);
  --transition-normal: all 0.3s ease;
  --border-glow: rgba(99, 102, 241, 0.3);
  --neon-shadow: 0 0 15px rgba(6, 182, 212, 0.5);
  --glow-cyan: 0 0 15px rgba(6, 182, 212, 0.5);
  --glow-indigo: 0 0 15px rgba(99, 102, 241, 0.5);
  --glow-purple: 0 0 15px rgba(168, 85, 247, 0.5);
  --transition-smooth: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

/* 배경 요소 스타일 */
.fixed-bg {
  position: fixed;
  inset: 0;
  overflow: hidden;
  pointer-events: none;
  z-index: -1;
}

.bg-blob {
  position: absolute;
  border-radius: 50%;
  filter: blur(3rem);
  opacity: 0.1;
}

.bg-indigo {
  top: 20%;
  left: 10%;
  width: 30vw;
  height: 30vw;
  background: rgba(99, 102, 241, 0.3);
}

.bg-purple {
  bottom: 10%;
  right: 10%;
  width: 25vw;
  height: 25vw;
  background: rgba(168, 85, 247, 0.3);
}

.bg-cyan {
  top: 40%;
  right: 20%;
  width: 20vw;
  height: 20vw;
  background: rgba(6, 182, 212, 0.3);
}

.grid-lines-vertical,
.grid-lines-horizontal {
  position: absolute;
  inset: 0;
  display: grid;
  opacity: 0.05;
  pointer-events: none;
}

.grid-lines-vertical {
  grid-template-columns: repeat(12, 1fr);
}

.grid-lines-horizontal {
  grid-template-rows: repeat(12, 1fr);
}

.grid-line {
  border-right: 1px solid rgba(6, 182, 212, 0.5);
}

.grid-lines-horizontal .grid-line {
  border-right: none;
  border-bottom: 1px solid rgba(6, 182, 212, 0.5);
}

/* 네비게이션 바 스타일 */
.futuristic-navbar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  background-color: rgba(17, 24, 39, 0.7);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border-bottom: 1px solid rgba(99, 102, 241, 0.3);
  z-index: 50;
  transition: all 0.3s ease;
  padding: 0.75rem 0;
}

.futuristic-navbar.scrolled {
  padding: 0.5rem 0;
  background-color: rgba(17, 24, 39, 0.9);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
}

.container {
  width: 100%;
  max-width: 1280px;
  margin: 0 auto;
  padding: 0 1.5rem;
}

.navbar-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

/* 로고 스타일 */
.logo-container {
  display: flex;
  align-items: center;
  cursor: pointer;
}

.logo-bg {
  position: relative;
  margin-right: 0.5rem;
}

.logo-glow {
  position: absolute;
  inset: 0;
  background-color: rgba(6, 182, 212, 0.3);
  border-radius: 0.375rem;
  filter: blur(4px);
}

.logo-box {
  width: 2.5rem;
  height: 2.5rem;
  border-radius: 0.375rem;
  background: linear-gradient(to bottom right, #6366f1, #a855f7);
  border: 1px solid rgba(99, 102, 241, 0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  box-shadow: 0 0 15px rgba(99, 102, 241, 0.2);
}

.logo-inner {
  position: absolute;
  inset: 3px;
  background-color: #111827;
  border-radius: 0.25rem;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.logo-inner::before {
  content: "";
  position: absolute;
  inset: 0;
  background: linear-gradient(to bottom right, rgba(99, 102, 241, 0.2), rgba(168, 85, 247, 0.2));
}

.logo-text {
  position: relative;
  font-weight: 700;
  font-size: 1rem;
  background: linear-gradient(to right, #06b6d4, #6366f1);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

.brand-name {
  font-size: 1.25rem;
  font-weight: 500;
  background: linear-gradient(to right, #6366f1, #06b6d4, #a855f7);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

/* 네비게이션 링크 스타일 */
.nav-links {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.nav-link {
  position: relative;
  display: inline-flex;
  align-items: center;
  gap: 0.25rem;
  color: #9ca3af;
  padding: 0.5rem 0.75rem;
  border-radius: 0.375rem;
  transition: all 0.3s ease;
  text-decoration: none;
  white-space: nowrap;
}

.nav-link svg {
  width: 1.25rem;
  height: 1.25rem;
  stroke-width: 1.5;
  flex-shrink: 0;
}

.nav-link::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 50%;
  width: 0;
  height: 2px;
  background: linear-gradient(to right, #06b6d4, #6366f1);
  transition: width 0.3s ease;
  transform: translateX(-50%);
}

.nav-link:hover {
  color: #06b6d4;
  text-shadow: 0 0 8px rgba(6, 182, 212, 0.3);
}

.nav-link:hover::after,
.router-link-active.nav-link::after {
  width: 80%;
}

.router-link-active.nav-link {
  color: #f3f4f6;
}

/* 버튼 스타일 수정 */
.btn-container {
  position: relative;
  margin-left: 1rem;
  display: flex;
  gap: 8px;
  z-index: 10;
}

.auth-btn {
  padding: 8px 16px;
  border-radius: 8px;
  font-weight: 600;
  text-decoration: none;
  transition: all 0.3s ease;
  position: relative;
  z-index: 2;
}

.login-btn {
  background: linear-gradient(135deg, var(--primary), var(--accent));
  color: white;
  border: none;
}

.login-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
}

.register-btn {
  background: transparent;
  border: 1px solid var(--primary);
  color: var(--text-primary);
}

.register-btn:hover {
  background: rgba(99, 102, 241, 0.1);
  transform: translateY(-2px);
}

/* 모바일 메뉴 토글 버튼 */
.mobile-menu-toggle {
  display: none;
  flex-direction: column;
  justify-content: space-between;
  width: 1.5rem;
  height: 1.25rem;
  background: transparent;
  border: none;
  cursor: pointer;
  padding: 0;
  z-index: 10;
}

.hamburger-line {
  display: block;
  width: 100%;
  height: 2px;
  background-color: #06b6d4;
  transition: all 0.3s ease;
  box-shadow: 0 0 5px rgba(6, 182, 212, 0.5);
}

.hamburger-line.active:nth-child(1) {
  transform: translateY(8px) rotate(45deg);
}

.hamburger-line.active:nth-child(2) {
  opacity: 0;
}

.hamburger-line.active:nth-child(3) {
  transform: translateY(-8px) rotate(-45deg);
}

/* 모바일 메뉴 */
.mobile-menu {
  display: none;
  height: 0;
  overflow: hidden;
  transition: height 0.3s ease;
}

.mobile-menu.open {
  height: auto;
}

.mobile-nav-link {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 1rem;
  color: #9ca3af;
  text-decoration: none;
  transition: all 0.3s ease;
  border-radius: 0.375rem;
  white-space: nowrap;
}

.mobile-nav-link:hover {
  color: #06b6d4;
  background-color: rgba(17, 24, 39, 0.5);
}

.mobile-nav-link svg {
  width: 1.25rem;
  height: 1.25rem;
  flex-shrink: 0;
}

.mobile-btn {
  display: block;
  width: 100%;
  margin-top: 0.5rem;
  padding: 0.75rem;
  background: linear-gradient(to right, #6366f1, #a855f7);
  border: none;
  border-radius: 0.5rem;
  font-size: 0.875rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.mobile-btn:hover {
  background: linear-gradient(to right, #4f46e5, #9333ea);
}

/* 반응형 */
@media (max-width: 768px) {
  .nav-links {
    display: none;
  }

  .mobile-menu-toggle {
    display: flex;
  }

  .mobile-menu {
    display: block;
    padding-top: 1rem;
  }

  .mobile-menu.open {
    padding-bottom: 1rem;
    border-top: 1px solid rgba(99, 102, 241, 0.2);
    margin-top: 0.5rem;
  }

  .brand-name {
    font-size: 1.125rem;
  }

  .logo-box {
    width: 2.25rem;
    height: 2.25rem;
  }

  .welcome-text {
    display: none;
  }
  
  .user-menu {
    margin-left: auto;
  }
}

/* 인증 관련 스타일 */
.welcome-text {
  color: var(--text-primary);
  margin-right: 16px;
  font-weight: 500;
}

.user-menu {
  display: flex;
  align-items: center;
}

.dropdown {
  position: relative;
  display: inline-block;
}

.dropdown-btn {
  background: transparent;
  border: none;
  cursor: pointer;
  padding: 8px;
  display: flex;
  align-items: center;
  color: var(--text-primary);
}

.dropdown-btn svg {
  width: 24px;
  height: 24px;
}

.dropdown-content {
  display: none;
  position: absolute;
  right: 0;
  min-width: 200px;
  background: var(--dark-bg);
  border: 1px solid rgba(99, 102, 241, 0.2);
  border-radius: 12px;
  padding: 8px;
  z-index: 1000;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.3);
}

.dropdown:hover .dropdown-content {
  display: block;
}

.dropdown-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px;
  color: var(--text-primary);
  text-decoration: none;
  border-radius: 8px;
  transition: var(--transition-smooth);
}

.dropdown-item svg {
  width: 20px;
  height: 20px;
}

.dropdown-item:hover {
  background: rgba(99, 102, 241, 0.1);
}

.logout-item {
  width: 100%;
  text-align: left;
  background: transparent;
  border: none;
  cursor: pointer;
  font-size: 1rem;
  color: #ef4444;
}

.logout-item:hover {
  background: rgba(239, 68, 68, 0.1);
}

.password-change-btn {
  width: 100%;
  text-align: left;
  background: transparent;
  border: none;
  cursor: pointer;
  font-size: 1rem;
  font-family: inherit;
}

.password-change-mobile-btn {
  width: 100%;
  text-align: left;
  background: transparent;
  border: none;
  cursor: pointer;
  font-size: inherit;
  font-family: inherit;
}

/* 모바일 인증 관련 스타일 수정 */
.mobile-auth-buttons {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 16px;
  border-top: 1px solid rgba(99, 102, 241, 0.2);
  margin-top: 8px;
  z-index: 10;
}

.mobile-auth-btn {
  width: 100%;
  padding: 12px;
  border-radius: 8px;
  font-weight: 600;
  text-align: center;
  text-decoration: none;
  transition: all 0.3s ease;
  position: relative;
  z-index: 2;
}

.mobile-auth-btn.login-btn {
  background: linear-gradient(135deg, var(--primary), var(--accent));
  color: white;
  border: none;
}

.mobile-auth-btn.login-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
}

.mobile-auth-btn.register-btn {
  background: transparent;
  border: 1px solid var(--primary);
  color: var(--text-primary);
}

.mobile-auth-btn.register-btn:hover {
  background: rgba(99, 102, 241, 0.1);
  transform: translateY(-2px);
}

.mobile-welcome-text {
  display: block;
  color: var(--text-primary);
  padding: 16px;
  text-align: center;
  border-top: 1px solid rgba(99, 102, 241, 0.2);
  margin-top: 8px;
}

.mobile-user-menu {
  border-top: 1px solid rgba(99, 102, 241, 0.2);
  margin-top: 8px;
}

.logout-link {
  color: #ef4444 !important;
  width: 100%;
  text-align: left;
  background: transparent;
  border: none;
  font-family: inherit;
  font-size: inherit;
}

.logout-link:hover {
  background: rgba(239, 68, 68, 0.1) !important;
}
</style> 