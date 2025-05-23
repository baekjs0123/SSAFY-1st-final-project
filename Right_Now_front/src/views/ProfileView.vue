<template>
  <div class="profile-container">
    <div class="profile-card">
      <div class="card-header">
        <div class="profile-avatar">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" d="M17.982 18.725A7.488 7.488 0 0012 15.75a7.488 7.488 0 00-5.982 2.975m11.963 0a9 9 0 10-11.963 0m11.963 0A8.966 8.966 0 0112 21a8.966 8.966 0 01-5.982-2.275M15 9.75a3 3 0 11-6 0 3 3 0 016 0z" />
          </svg>
        </div>
        <h2 class="title">{{ authStore.username }}님의 프로필</h2>
        <p class="subtitle">개인 정보를 관리하고 업데이트하세요</p>
      </div>
      
      <div class="profile-info">
        <div class="info-section">
          <h3 class="section-title">기본 정보</h3>
          <div class="info-grid">
            <div class="info-item">
              <span class="info-label">사용자명</span>
              <span class="info-value">{{ user?.username || '-' }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">이메일</span>
              <span class="info-value">{{ user?.email || '-' }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">나이</span>
              <span class="info-value">{{ user?.age ? `${user.age}세` : '-' }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">가입일</span>
              <span class="info-value">{{ formatDate(user?.date_joined) }}</span>
            </div>
          </div>
        </div>

        <div class="info-section">
          <h3 class="section-title">재정 정보</h3>
          <div class="info-grid">
            <div class="info-item">
              <span class="info-label">현재 자산</span>
              <span class="info-value">{{ formatCurrency(user?.current_assets) }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">연봉</span>
              <span class="info-value">{{ formatCurrency(user?.salary) }}</span>
            </div>
          </div>
        </div>
      </div>

      <div class="action-buttons">
        <router-link to="/profile/edit" class="edit-btn">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" d="M16.862 4.487l1.687-1.688a1.875 1.875 0 112.652 2.652L10.582 16.07a4.5 4.5 0 01-1.897 1.13L6 18l.8-2.685a4.5 4.5 0 011.13-1.897l8.932-8.931zm0 0L19.5 7.125M18 14v4.75A2.25 2.25 0 0115.75 21H5.25A2.25 2.25 0 013 18.75V8.25A2.25 2.25 0 015.25 6H10" />
          </svg>
          프로필 수정
        </router-link>
        
        <router-link to="/change-password" class="password-btn">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" d="M15.75 5.25a3 3 0 013 3m3 0a6 6 0 01-7.029 5.912c-.563-.097-1.159.026-1.563.43L10.5 17.25H8.25v2.25H6v2.25H2.25v-2.818c0-.597.237-1.17.659-1.591l6.499-6.499c.404-.404.527-1 .43-1.563A6 6 0 1121.75 8.25z" />
          </svg>
          비밀번호 변경
        </router-link>
        
        <button @click="handleLogout" class="logout-btn">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" d="M15.75 9V5.25A2.25 2.25 0 0013.5 3h-6a2.25 2.25 0 00-2.25 2.25v13.5A2.25 2.25 0 007.5 21h6a2.25 2.25 0 002.25-2.25V15M12 9l-3 3m0 0l3 3m-3-3h12.75" />
          </svg>
          로그아웃
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/authStore'

const router = useRouter()
const authStore = useAuthStore()
const user = ref(null)

const formatDate = (dateString) => {
  if (!dateString) return '-'
  const date = new Date(dateString)
  return date.toLocaleDateString('ko-KR', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}

const formatCurrency = (amount) => {
  if (!amount) return '-'
  return new Intl.NumberFormat('ko-KR', {
    style: 'currency',
    currency: 'KRW'
  }).format(amount)
}

const handleLogout = async () => {
  if (confirm('로그아웃 하시겠습니까?')) {
    await authStore.logout()
    router.push('/')
  }
}

onMounted(async () => {
  if (authStore.isAuthenticated) {
    const result = await authStore.fetchUserProfile()
    if (result.success) {
      user.value = result.user
    }
  } else {
    router.push('/login')
  }
})
</script>

<style scoped>
.profile-container {
  min-height: calc(100vh - 70px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.profile-card {
  background: linear-gradient(145deg, rgba(17, 24, 39, 0.8), rgba(31, 41, 55, 0.8));
  backdrop-filter: blur(20px);
  border: 1px solid rgba(99, 102, 241, 0.2);
  border-radius: 24px;
  padding: 40px;
  width: 100%;
  max-width: 600px;
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5),
              0 0 0 1px rgba(255, 255, 255, 0.05);
}

.card-header {
  text-align: center;
  margin-bottom: 32px;
}

.profile-avatar {
  width: 80px;
  height: 80px;
  background: linear-gradient(135deg, var(--primary), var(--accent));
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 16px;
  box-shadow: 0 10px 25px rgba(99, 102, 241, 0.3);
}

.profile-avatar svg {
  width: 40px;
  height: 40px;
  color: white;
}

.title {
  font-size: 2rem;
  font-weight: 700;
  background: linear-gradient(135deg, #6366f1, #a855f7);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: 8px;
}

.subtitle {
  color: var(--text-secondary);
  font-size: 0.95rem;
}

.profile-info {
  margin-bottom: 32px;
}

.info-section {
  margin-bottom: 24px;
}

.section-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 16px;
  padding-bottom: 8px;
  border-bottom: 1px solid rgba(75, 85, 99, 0.3);
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 16px;
}

.info-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: rgba(17, 24, 39, 0.4);
  border: 1px solid rgba(75, 85, 99, 0.3);
  border-radius: 12px;
  transition: all 0.3s ease;
}

.info-item:hover {
  background: rgba(17, 24, 39, 0.6);
  border-color: rgba(99, 102, 241, 0.3);
}

.info-label {
  font-weight: 500;
  color: var(--text-secondary);
  font-size: 0.9rem;
}

.info-value {
  font-weight: 600;
  color: var(--text-primary);
  text-align: right;
}

.action-buttons {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  gap: 12px;
}

.edit-btn,
.password-btn,
.logout-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 14px 20px;
  border-radius: 12px;
  font-weight: 600;
  font-size: 0.95rem;
  text-decoration: none;
  border: none;
  cursor: pointer;
  transition: all 0.3s ease;
}

.edit-btn {
  background: linear-gradient(135deg, var(--primary), var(--accent));
  color: white;
}

.password-btn {
  background: linear-gradient(135deg, var(--secondary), #0891b2);
  color: white;
}

.logout-btn {
  background: linear-gradient(135deg, #ef4444, #dc2626);
  color: white;
}

.edit-btn:hover,
.password-btn:hover,
.logout-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.3);
}

.edit-btn svg,
.password-btn svg,
.logout-btn svg {
  width: 20px;
  height: 20px;
}

@media (max-width: 640px) {
  .profile-card {
    padding: 24px;
    margin: 20px;
  }
  
  .title {
    font-size: 1.75rem;
  }
  
  .info-grid {
    grid-template-columns: 1fr;
  }
  
  .action-buttons {
    grid-template-columns: 1fr;
  }
  
  .info-item {
    flex-direction: column;
    gap: 4px;
    text-align: center;
  }
  
  .info-value {
    text-align: center;
  }
}
</style> 