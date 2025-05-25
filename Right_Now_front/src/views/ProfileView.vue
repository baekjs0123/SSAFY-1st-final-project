<template>
  <div class="profile-container">
    <div class="profile-card">
      <div class="card-header">
        <div class="profile-avatar">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" d="M17.982 18.725A7.488 7.488 0 0012 15.75a7.488 7.488 0 00-5.982 2.975m11.963 0a9 9 0 10-11.963 0m11.963 0A8.966 8.966 0 0112 21a8.966 8.966 0 01-5.982-2.275M15 9.75a3 3 0 11-6 0 3 3 0 016 0z" />
          </svg>
        </div>
        <h2 class="title">{{ authStore.displayName }}님의 프로필</h2>
        <p class="subtitle">개인 정보를 관리하고 업데이트하세요</p>
      </div>
      
      <div class="profile-info">
        <div class="info-section">
          <h3 class="section-title">기본 정보</h3>
          <div class="info-grid">
            <div class="info-item">
              <span class="info-label">사용자명</span>
              <span class="info-value">{{ authStore.displayName || '-' }}</span>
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

        <!-- 가입한 상품 섹션 -->
        <div class="info-section">
          <h3 class="section-title">
            가입한 금융상품 
            <span class="product-count">({{ subscriptions.length }}개)</span>
          </h3>
          
          <div v-if="loading" class="loading">
            데이터를 불러오는 중...
          </div>
          
          <div v-else-if="subscriptions.length === 0" class="no-products">
            <p>가입한 금융상품이 없습니다.</p>
            <div class="product-links">
              <router-link to="/deposit" class="product-link">예금 상품 보기</router-link>
              <router-link to="/saving" class="product-link">적금 상품 보기</router-link>
            </div>
          </div>
          
          <div v-else class="products-section">
            <div class="products-list">
              <div 
                v-for="subscription in subscriptions" 
                :key="subscription.id"
                class="product-card"
              >
                <div class="product-header">
                  <div class="product-type">
                    {{ subscription.product_type === 'deposit' ? '예금' : '적금' }}
                  </div>
                  <div class="product-date">{{ formatDate(subscription.subscribed_at) }}</div>
                </div>
                <div class="product-name">{{ subscription.product_name }}</div>
                <div class="product-bank">{{ subscription.bank_name }}</div>
                <div class="product-details">
                  <div class="detail-item">
                    <span class="detail-label">기간</span>
                    <span class="detail-value">{{ subscription.save_term }}개월</span>
                  </div>
                  <div class="detail-item">
                    <span class="detail-label">기본금리</span>
                    <span class="detail-value">{{ subscription.interest_rate }}%</span>
                  </div>
                  <div class="detail-item">
                    <span class="detail-label">최고금리</span>
                    <span class="detail-value highlight">{{ subscription.max_interest_rate }}%</span>
                  </div>
                </div>
              </div>
            </div>
            
            <!-- 금리 차트 -->
            <div class="chart-section" v-if="subscriptions.length > 0">
              <h4 class="chart-title">가입 상품 금리 비교</h4>
              <div class="chart-container">
                <Bar 
                  :data="chartData" 
                  :options="chartOptions"
                  :key="chartKey"
                />
              </div>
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
import { ref, onMounted, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/authStore'
import axios from 'axios'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js'
import { Bar } from 'vue-chartjs'

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
)

const router = useRouter()
const authStore = useAuthStore()
const user = ref(null)
const subscriptions = ref([])
const loading = ref(false)
const chartKey = ref(0)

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

// 가입한 상품 조회
const fetchSubscriptions = async () => {
  loading.value = true
  try {
    const response = await axios.get('http://localhost:8000/finance/user-subscriptions/', {
      headers: {
        'Authorization': `Bearer ${authStore.accessToken}`
      }
    })
    subscriptions.value = response.data.subscriptions
  } catch (error) {
    console.error('가입 상품 조회 중 오류:', error)
    subscriptions.value = []
  } finally {
    loading.value = false
  }
}

// 차트 데이터
const chartData = computed(() => {
  if (subscriptions.value.length === 0) return { labels: [], datasets: [] }
  
  const labels = subscriptions.value.map(sub => 
    `${sub.product_name.length > 20 ? sub.product_name.substring(0, 20) + '...' : sub.product_name}`
  )
  
  const basicRates = subscriptions.value.map(sub => sub.interest_rate || 0)
  const maxRates = subscriptions.value.map(sub => sub.max_interest_rate || 0)
  
  return {
    labels,
    datasets: [
      {
        label: '기본 금리',
        data: basicRates,
        backgroundColor: 'rgba(99, 102, 241, 0.7)',
        borderColor: 'rgba(99, 102, 241, 1)',
        borderWidth: 2,
        borderRadius: 4,
      },
      {
        label: '최고 우대금리',
        data: maxRates,
        backgroundColor: 'rgba(6, 182, 212, 0.7)',
        borderColor: 'rgba(6, 182, 212, 1)',
        borderWidth: 2,
        borderRadius: 4,
      }
    ]
  }
})

// 차트 옵션
const chartOptions = computed(() => ({
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      display: true,
      position: 'top',
      labels: {
        color: '#e5e7eb',
        font: {
          size: 12
        }
      }
    },
    title: {
      display: false
    },
    tooltip: {
      mode: 'index',
      intersect: false,
      backgroundColor: 'rgba(17, 24, 39, 0.9)',
      titleColor: '#e5e7eb',
      bodyColor: '#e5e7eb',
      borderColor: 'rgba(99, 102, 241, 0.3)',
      borderWidth: 1,
      callbacks: {
        afterLabel: function(context) {
          const subscription = subscriptions.value[context.dataIndex]
          return [
            `은행: ${subscription.bank_name}`,
            `기간: ${subscription.save_term}개월`,
            `유형: ${subscription.product_type === 'deposit' ? '예금' : '적금'}`
          ]
        }
      }
    }
  },
  scales: {
    x: {
      grid: {
        color: 'rgba(75, 85, 99, 0.3)',
      },
      ticks: {
        color: '#9ca3af',
        font: {
          size: 11
        },
        maxRotation: 45,
        minRotation: 0
      }
    },
    y: {
      beginAtZero: true,
      grid: {
        color: 'rgba(75, 85, 99, 0.3)',
      },
      ticks: {
        color: '#9ca3af',
        font: {
          size: 11
        },
        callback: function(value) {
          return value + '%'
        }
      },
      title: {
        display: true,
        text: '금리 (%)',
        color: '#e5e7eb',
        font: {
          size: 12,
          weight: 'bold'
        }
      }
    }
  },
  elements: {
    bar: {
      borderSkipped: false,
    }
  }
}))

// 차트 데이터가 변경될 때마다 차트를 다시 렌더링
watch(subscriptions, () => {
  chartKey.value += 1
}, { deep: true })

onMounted(async () => {
  if (authStore.isAuthenticated) {
    const result = await authStore.fetchUserProfile()
    if (result.success) {
      user.value = result.user
    }
    await fetchSubscriptions()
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
  max-width: 900px;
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
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.info-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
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

/* 가입한 상품 섹션 스타일 */
.product-count {
  font-size: 0.9rem;
  color: var(--accent);
  font-weight: 500;
}

.loading {
  text-align: center;
  padding: 20px;
  color: var(--text-secondary);
  font-style: italic;
}

.no-products {
  text-align: center;
  padding: 30px 20px;
  background: rgba(17, 24, 39, 0.4);
  border: 1px solid rgba(75, 85, 99, 0.3);
  border-radius: 12px;
}

.no-products p {
  color: var(--text-secondary);
  margin-bottom: 20px;
  font-size: 1rem;
}

.product-links {
  display: flex;
  gap: 12px;
  justify-content: center;
  flex-wrap: wrap;
}

.product-link {
  padding: 10px 20px;
  background: linear-gradient(135deg, var(--primary), var(--accent));
  color: white;
  text-decoration: none;
  border-radius: 8px;
  font-weight: 500;
  font-size: 0.9rem;
  transition: all 0.3s ease;
}

.product-link:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(99, 102, 241, 0.3);
}

.products-section {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.products-list {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 16px;
}

.product-card {
  background: rgba(17, 24, 39, 0.4);
  border: 1px solid rgba(75, 85, 99, 0.3);
  border-radius: 12px;
  padding: 20px;
  transition: all 0.3s ease;
}

.product-card:hover {
  background: rgba(17, 24, 39, 0.6);
  border-color: rgba(99, 102, 241, 0.3);
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.3);
}

.product-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.product-type {
  background: linear-gradient(135deg, var(--primary), var(--accent));
  color: white;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 0.8rem;
  font-weight: 600;
}

.product-date {
  color: var(--text-secondary);
  font-size: 0.8rem;
}

.product-name {
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 8px;
  line-height: 1.4;
}

.product-bank {
  color: var(--accent);
  font-weight: 500;
  margin-bottom: 16px;
  font-size: 0.95rem;
}

.product-details {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.detail-item {
  text-align: center;
}

.detail-label {
  display: block;
  color: var(--text-secondary);
  font-size: 0.8rem;
  margin-bottom: 4px;
}

.detail-value {
  display: block;
  color: var(--text-primary);
  font-weight: 600;
  font-size: 0.9rem;
}

.detail-value.highlight {
  color: var(--accent);
  font-weight: 700;
}

/* 차트 섹션 스타일 */
.chart-section {
  background: rgba(17, 24, 39, 0.4);
  border: 1px solid rgba(75, 85, 99, 0.3);
  border-radius: 12px;
  padding: 24px;
}

.chart-title {
  color: var(--text-primary);
  font-size: 1.2rem;
  font-weight: 600;
  margin-bottom: 20px;
  text-align: center;
}

.chart-container {
  height: 300px;
  position: relative;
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
  
  .products-list {
    grid-template-columns: 1fr;
  }
  
  .product-details {
    grid-template-columns: 1fr;
    gap: 8px;
  }
  
  .product-links {
    flex-direction: column;
    align-items: center;
  }
  
  .chart-container {
    height: 250px;
  }
}
</style> 