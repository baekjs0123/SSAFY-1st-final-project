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
              <div class="item-with-edit">
                <div class="item-content">
                  <span class="info-label">나이</span>
                  <span class="info-value">{{ user?.age ? `${user.age}세` : '-' }}</span>
                </div>
                <button @click="editAge" class="edit-field-btn">수정하기</button>
              </div>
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
              <div class="item-with-edit">
                <div class="item-content">
                  <span class="info-label">현재 자산</span>
                  <span class="info-value">{{ formatCurrency(user?.current_assets) }}</span>
                </div>
                <button @click="editCurrentAssets" class="edit-field-btn">수정하기</button>
              </div>
            </div>
            <div class="info-item">
              <div class="item-with-edit">
                <div class="item-content">
                  <span class="info-label">연봉</span>
                  <span class="info-value">{{ formatCurrency(user?.salary) }}</span>
                </div>
                <button @click="editSalary" class="edit-field-btn">수정하기</button>
              </div>
            </div>
          </div>
        </div>

        <div class="info-section">
          <h3 class="section-title">저축 정보</h3>
          <div class="info-grid">
            <div class="info-item">
              <div class="item-with-edit">
                <div class="item-content">
                  <span class="info-label">저축성향</span>
                  <span class="info-value">{{ user?.savings_type_display || '-' }}</span>
                </div>
                <button @click="editSavingsType" class="edit-field-btn">수정하기</button>
              </div>
            </div>
            <div class="info-item">
              <div class="item-with-edit">
                <div class="item-content">
                  <span class="info-label">주거래 은행</span>
                  <span class="info-value">{{ user?.main_bank || '-' }}</span>
                </div>
                <button @click="editMainBank" class="edit-field-btn">수정하기</button>
              </div>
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
                class="product-card clickable"
                @click="goToProductDetail(subscription)"
              >
                <div class="product-header">
                  <div class="product-type">
                    {{ subscription.product_type === 'deposit' ? '예금' : '적금' }}
                  </div>
                  <div class="product-header-right">
                    <div class="product-date">{{ formatDate(subscription.subscribed_at) }}</div>
                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor" class="click-icon">
                      <path stroke-linecap="round" stroke-linejoin="round" d="M13.5 4.5L21 12m0 0l-7.5 7.5M21 12H3" />
                    </svg>
                  </div>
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
                <div class="product-footer">
                  <span class="detail-link">상세보기</span>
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
        <router-link to="/change-password" class="password-btn">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" d="M15.75 5.25a3 3 0 013 3m3 0a6 6 0 01-7.029 5.912c-.563-.097-1.159.026-1.563.43L10.5 17.25H8.25v2.25H6v2.25H2.25v-2.818c0-.597.237-1.17.659-1.591l6.499-6.499c.404-.404.527-1 .43-1.563A6 6 0 1 1 21.75 8.25z" />
          </svg>
          비밀번호 변경
        </router-link>
        
        <router-link to="/withdrawal" class="withdrawal-btn">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" d="M22 10.5h-6m-2.25-4.125a3.375 3.375 0 11-6.75 0 3.375 3.375 0 016.75 0zM4 19.5a8.25 8.25 0 0116.5 0" />
          </svg>
          회원탈퇴
        </router-link>
        
        <button @click="handleLogout" class="logout-btn">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" d="M15.75 9V5.25A2.25 2.25 0 0013.5 3h-6a2.25 2.25 0 00-2.25 2.25v13.5A2.25 2.25 0 007.5 21h6a2.25 2.25 0 002.25-2.25V15M12 9l-3 3m0 0l3 3m-3-3h12.75" />
          </svg>
          로그아웃
        </button>
      </div>
    </div>

    <!-- 수정 모달 -->
    <div v-if="showModal" class="modal-overlay" @click="closeModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>{{ modalTitle }}</h3>
          <button @click="closeModal" class="close-btn">&times;</button>
        </div>
        
        <div class="modal-body">
          <!-- 일반 입력 필드 -->
          <div v-if="modalType === 'age' || modalType === 'current_assets' || modalType === 'salary'">
            <label class="input-label">
              {{ modalType === 'age' ? '나이' : modalType === 'current_assets' ? '현재 자산' : '연봉' }}
            </label>
            
            <!-- 나이 입력 -->
            <div v-if="modalType === 'age'">
              <input
                v-model="editValue"
                type="number"
                placeholder="나이를 입력하세요"
                class="input-field"
                min="0"
                max="200"
              />
              <div class="input-help">
                0세부터 200세까지 입력 가능합니다
              </div>
            </div>
            
            <!-- 금액 입력 (현재 자산, 연봉) -->
            <div v-else class="amount-input-container">
              <div class="amount-input-wrapper">
                <input
                  v-model="formattedEditValue"
                  @input="handleAmountInput"
                  type="text"
                  placeholder="금액을 입력하세요"
                  class="input-field amount-input"
                />
                <div class="amount-controls">
                  <button @click="adjustValue(true)" class="amount-btn up-btn" type="button">
                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor">
                      <path stroke-linecap="round" stroke-linejoin="round" d="m4.5 15.75 7.5-7.5 7.5 7.5" />
                    </svg>
                  </button>
                  <button @click="adjustValue(false)" class="amount-btn down-btn" type="button">
                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor">
                      <path stroke-linecap="round" stroke-linejoin="round" d="m19.5 8.25-7.5 7.5-7.5-7.5" />
                    </svg>
                  </button>
                </div>
              </div>
              <div class="korean-won-display">
                {{ koreanWonDisplay }}
              </div>
              <div class="input-help">
                화살표 버튼으로 50만원 단위로 조정할 수 있습니다
              </div>
            </div>
          </div>

          <!-- 저축성향 선택 -->
          <div v-else-if="modalType === 'savings_type'">
            <label class="input-label">저축성향</label>
            <div class="radio-group">
              <label
                v-for="option in savingsTypeOptions"
                :key="option.value"
                class="radio-item"
              >
                <input
                  type="radio"
                  v-model="selectedSavingsType"
                  :value="option.value"
                  class="radio-input"
                />
                <span class="radio-label">{{ option.label }}</span>
              </label>
            </div>
          </div>

          <!-- 은행 선택 -->
          <div v-else-if="modalType === 'main_bank'">
            <label class="input-label">주거래 은행</label>
            <select v-model="editValue" class="select-field">
              <option value="">은행을 선택하세요</option>
              <option v-for="bank in banks" :key="bank" :value="bank">
                {{ bank }}
              </option>
            </select>
          </div>
        </div>
        
        <div class="modal-footer">
          <button @click="closeModal" class="cancel-btn">취소</button>
          <button @click="saveEdit" class="save-btn">저장</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/authStore'
import axios from 'axios'
import { showError, showWarning, showSuccess } from '@/components/NotificationSystem.vue'
import { showConfirm } from '@/components/ConfirmDialog.vue'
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

// 모달 관련 상태
const showModal = ref(false)
const modalType = ref('')
const modalTitle = ref('')
const editValue = ref('')
const banks = ref([])
const selectedSavingsType = ref('')

// 저축성향 옵션
const savingsTypeOptions = [
  { value: 'frugal', label: '알뜰형' },
  { value: 'challenge', label: '도전형' },
  { value: 'steady', label: '성실형' }
]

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
  await authStore.logout()
  router.push('/')
}

// 상품 상세페이지로 이동
const goToProductDetail = (subscription) => {
  const productType = subscription.product_type
  const productCode = subscription.product_code
  
  if (productType === 'deposit') {
    router.push(`/deposit/${productCode}`)
  } else if (productType === 'saving') {
    router.push(`/saving/${productCode}`)
  }
}

// 은행 목록 조회
const fetchBanks = async () => {
  try {
    const response = await axios.get('http://localhost:8000/accounts/banks/')
    banks.value = response.data.banks
  } catch (error) {
    console.error('은행 목록 조회 오류:', error)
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

// 개별 필드 수정 함수들
const editAge = () => {
  modalType.value = 'age'
  modalTitle.value = '나이 수정'
  editValue.value = user.value?.age || ''
  showModal.value = true
}

const editCurrentAssets = () => {
  modalType.value = 'current_assets'
  modalTitle.value = '현재 자산 수정'
  editValue.value = user.value?.current_assets?.toString() || '0'
  showModal.value = true
}

const editSalary = () => {
  modalType.value = 'salary'
  modalTitle.value = '연봉 수정'
  editValue.value = user.value?.salary?.toString() || '0'
  showModal.value = true
}

const editSavingsType = () => {
  modalType.value = 'savings_type'
  modalTitle.value = '저축성향 수정'
  selectedSavingsType.value = user.value?.savings_type || ''
  showModal.value = true
}

const editMainBank = async () => {
  modalType.value = 'main_bank'
  modalTitle.value = '주거래 은행 수정'
  await fetchBanks()
  editValue.value = user.value?.main_bank || ''
  showModal.value = true
}

// 금액 입력 핸들러
const handleAmountInput = (event) => {
  const value = event.target.value
  const cleanValue = removeCommas(value)
  // 숫자만 허용하고 9999조9999억9999만9999원 이상 제한
  if (/^\d*$/.test(cleanValue)) {
    const numValue = parseInt(cleanValue) || 0
    // 9999조9999억9999만9999원 이상이면 제한
    if (numValue > 9999999999999999) {
      editValue.value = '9999999999999999'
      event.target.value = formatNumber('9999999999999999')
      showWarning('9999조9999억9999만9999원을 초과할 수 없습니다.')
    } else {
      editValue.value = cleanValue
    }
  } else {
    // 숫자가 아닌 문자가 입력되면 원래 값으로 복원
    event.target.value = formatNumber(editValue.value)
  }
}

// 모달 닫기
const closeModal = () => {
  showModal.value = false
  modalType.value = ''
  modalTitle.value = ''
  editValue.value = ''
  selectedSavingsType.value = ''
}

// 수정 저장
const saveEdit = async () => {
  if (modalType.value === 'age' && (editValue.value === '' || editValue.value === null || editValue.value === undefined)) {
    showWarning('나이를 입력해주세요.')
    return
  }

  if (modalType.value === 'age' && editValue.value !== '' && editValue.value !== null && editValue.value !== undefined) {
    const age = parseInt(editValue.value)
    if (age < 0 || age > 200) {
      showWarning('나이는 0세 이상 200세 이하여야 합니다.')
      return
    }
  }

  if ((modalType.value === 'current_assets' || modalType.value === 'salary') && !editValue.value) {
    showWarning('금액을 입력해주세요.')
    return
  }

  if (modalType.value === 'savings_type' && !selectedSavingsType.value) {
    showWarning('저축성향을 선택해주세요.')
    return
  }

  try {
    let endpoint = ''
    let data = {}

    switch (modalType.value) {
      case 'age':
        endpoint = 'http://localhost:8000/accounts/profile/age/'
        data = { age: parseInt(editValue.value) }
        break
      case 'current_assets':
        endpoint = 'http://localhost:8000/accounts/profile/current-assets/'
        data = { current_assets: parseInt(removeCommas(editValue.value)) }
        break
      case 'salary':
        endpoint = 'http://localhost:8000/accounts/profile/salary/'
        data = { salary: parseInt(removeCommas(editValue.value)) }
        break
      case 'savings_type':
        endpoint = 'http://localhost:8000/accounts/profile/savings-type/'
        data = { savings_type: selectedSavingsType.value }
        break
      case 'main_bank':
        endpoint = 'http://localhost:8000/accounts/profile/main-bank/'
        data = { main_bank: editValue.value }
        break
    }

    const response = await axios.patch(endpoint, data, {
      headers: {
        'Authorization': `Bearer ${authStore.accessToken}`,
        'Content-Type': 'application/json'
      }
    })

    if (response.status === 200) {
      showSuccess(response.data.message)
      // 프로필 정보 다시 로드
      const result = await authStore.fetchUserProfile()
      if (result.success) {
        user.value = result.user
        // 테스트를 위한 임시 데이터 (실제 DB에 저장되지 않은 경우)
        if (!user.value.savings_type_display) {
          user.value.savings_type_display = user.value.savings_type ? 
            savingsTypeOptions.find(opt => opt.value === user.value.savings_type)?.label : '-'
        }
      }
      closeModal()
    }
  } catch (error) {
    console.error('수정 오류:', error)
    if (error.response?.data?.error) {
      showError(error.response.data.error)
    } else {
      showError('수정 중 오류가 발생했습니다.')
    }
  }
}

// 숫자 포맷팅 함수 (3자리마다 쉼표)
const formatNumber = (num) => {
  if (!num) return ''
  return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',')
}

// 쉼표 제거 함수
const removeCommas = (str) => {
  return str.replace(/,/g, '')
}

// 원화 단위로 변환하는 함수
const formatKoreanWon = (amount) => {
  if (!amount || amount === 0) return '0원'
  
  const num = parseInt(amount)
  
  // 9999조9999억9999만9999원 초과 제한
  if (num > 9999999999999999) return '9999조 9999억 9999만 9999원 초과'
  
  let result = ''
  let remaining = num
  
  // 조 (10^12) - 9999조까지만
  if (remaining >= 1000000000000) {
    const 조수 = Math.floor(remaining / 1000000000000)
    // 9999조를 초과하지 않도록 제한
    const 실제조수 = Math.min(조수, 9999)
    result += `${실제조수}조`
    remaining = remaining % 1000000000000
  }
  
  // 억 (10^8) - 9999억까지만
  if (remaining >= 100000000) {
    const 억수 = Math.floor(remaining / 100000000)
    // 9999억을 초과하지 않도록 제한
    const 실제억수 = Math.min(억수, 9999)
    result += `${실제억수}억`
    remaining = remaining % 100000000
  }
  
  // 만 (10^4) - 9999만까지만
  if (remaining >= 10000) {
    const 만수 = Math.floor(remaining / 10000)
    // 9999만을 초과하지 않도록 제한
    const 실제만수 = Math.min(만수, 9999)
    result += `${실제만수}만`
    remaining = remaining % 10000
  }
  
  // 나머지 (1~9999)
  if (remaining > 0) {
    // 9999를 초과하지 않도록 제한
    const 실제나머지 = Math.min(remaining, 9999)
    result += `${실제나머지}`
  }
  
  return result + '원'
}

// 작은 숫자(1~9999)를 한국어로 변환 (만 단위 미만일 때만 사용)
const formatSmallNumber = (num) => {
  if (num === 0) return ''
  
  let result = ''
  
  const 천 = Math.floor(num / 1000)
  const 백 = Math.floor((num % 1000) / 100)
  const 십 = Math.floor((num % 100) / 10)
  const 일 = num % 10
  
  if (천 > 0) result += `${천}천`
  if (백 > 0) result += `${백}백`
  if (십 > 0) result += `${십}십`
  if (일 > 0) result += `${일}`
  
  return result
}

// 입력값 변화 감지를 위한 computed
const formattedEditValue = computed(() => {
  return formatNumber(removeCommas(editValue.value))
})

const koreanWonDisplay = computed(() => {
  const cleanValue = removeCommas(editValue.value)
  return formatKoreanWon(cleanValue)
})

// 50만원 단위로 증가/감소
const adjustValue = (increment) => {
  const currentValue = parseInt(removeCommas(editValue.value)) || 0
  let newValue = Math.max(0, currentValue + (increment ? 500000 : -500000))
  
  // 9999조9999억9999만9999원 이상이면 제한
  if (newValue > 9999999999999999) {
    newValue = 9999999999999999
    showWarning('9999조9999억9999만9999원을 초과할 수 없습니다.')
  }
  
  editValue.value = newValue.toString()
}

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

.item-with-edit {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
}

.item-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex: 1;
}

.edit-field-btn {
  background: linear-gradient(135deg, #10b981, #059669);
  color: white;
  border: none;
  padding: 6px 12px;
  border-radius: 6px;
  font-size: 0.75rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
  margin-left: 12px;
}

.edit-field-btn:hover {
  background: linear-gradient(135deg, #059669, #047857);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
}

.info-label {
  font-weight: 500;
  color: var(--text-secondary);
  font-size: 0.9rem;
}

.info-value {
  font-weight: 600;
  color: var(--text-primary);
}

.action-buttons {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  gap: 12px;
}

.password-btn,
.withdrawal-btn,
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

.password-btn {
  background: linear-gradient(135deg, var(--secondary), #0891b2);
  color: white;
}

.withdrawal-btn {
  background: linear-gradient(135deg, #f59e0b, #d97706);
  color: white;
}

.logout-btn {
  background: linear-gradient(135deg, #ef4444, #dc2626);
  color: white;
}

.password-btn:hover,
.withdrawal-btn:hover,
.logout-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.3);
}

.password-btn svg,
.withdrawal-btn svg,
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

.product-card.clickable {
  cursor: pointer;
}

.product-card:hover {
  background: rgba(17, 24, 39, 0.6);
  border-color: rgba(99, 102, 241, 0.3);
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.3);
}

.product-card.clickable:hover {
  background: rgba(17, 24, 39, 0.7);
  border-color: rgba(99, 102, 241, 0.5);
  transform: translateY(-3px);
  box-shadow: 0 12px 30px rgba(99, 102, 241, 0.2);
}

.product-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.product-header-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.click-icon {
  width: 16px;
  height: 16px;
  color: var(--text-secondary);
  transition: all 0.3s ease;
  opacity: 0.6;
}

.product-card.clickable:hover .click-icon {
  color: var(--accent);
  opacity: 1;
  transform: translateX(2px);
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

.product-footer {
  margin-top: 16px;
  padding-top: 12px;
  border-top: 1px solid rgba(75, 85, 99, 0.2);
  text-align: center;
}

.detail-link {
  color: var(--accent);
  font-size: 0.9rem;
  font-weight: 500;
  transition: all 0.3s ease;
  opacity: 0.8;
}

.product-card.clickable:hover .detail-link {
  opacity: 1;
  color: #60a5fa;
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

/* 모달 스타일 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  backdrop-filter: blur(4px);
}

.modal-content {
  background: linear-gradient(145deg, rgba(17, 24, 39, 0.95), rgba(31, 41, 55, 0.95));
  border: 1px solid rgba(99, 102, 241, 0.3);
  border-radius: 16px;
  padding: 0;
  width: 90%;
  max-width: 400px;
  max-height: 80vh;
  overflow: hidden;
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.8);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid rgba(75, 85, 99, 0.3);
}

.modal-header h3 {
  color: var(--text-primary);
  font-size: 1.2rem;
  font-weight: 600;
  margin: 0;
}

.close-btn {
  background: none;
  border: none;
  color: var(--text-secondary);
  font-size: 1.5rem;
  cursor: pointer;
  padding: 0;
  width: 30px;
  height: 30px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 6px;
  transition: all 0.3s ease;
}

.close-btn:hover {
  background: rgba(239, 68, 68, 0.2);
  color: #ef4444;
}

.modal-body {
  padding: 24px;
}

.input-label {
  display: block;
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: 8px;
  font-size: 0.9rem;
}

.input-field,
.select-field {
  width: 100%;
  padding: 12px 16px;
  background: rgba(17, 24, 39, 0.6);
  border: 1px solid rgba(75, 85, 99, 0.4);
  border-radius: 8px;
  color: var(--text-primary);
  font-size: 0.95rem;
  transition: all 0.3s ease;
}

.input-field:focus,
.select-field:focus {
  outline: none;
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.input-help {
  font-size: 0.8rem;
  color: var(--text-secondary);
  margin-top: 6px;
}

.radio-group {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.radio-item {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  padding: 8px 12px;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.radio-item:hover {
  background: rgba(59, 130, 246, 0.1);
}

.radio-input {
  width: 16px;
  height: 16px;
  accent-color: #3b82f6;
}

.radio-label {
  color: var(--text-primary);
  font-size: 0.95rem;
  font-weight: 500;
}

.modal-footer {
  display: flex;
  gap: 12px;
  padding: 20px 24px;
  border-top: 1px solid rgba(75, 85, 99, 0.3);
  background: rgba(17, 24, 39, 0.3);
}

.cancel-btn,
.save-btn {
  flex: 1;
  padding: 10px 16px;
  border: none;
  border-radius: 8px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.cancel-btn {
  background: rgba(75, 85, 99, 0.6);
  color: var(--text-primary);
}

.cancel-btn:hover {
  background: rgba(75, 85, 99, 0.8);
}

.save-btn {
  background: linear-gradient(135deg, #3b82f6, #1d4ed8);
  color: white;
}

.save-btn:hover {
  background: linear-gradient(135deg, #2563eb, #1e40af);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
}

/* 금액 입력 관련 스타일 */
.amount-input-container {
  position: relative;
}

.amount-input-wrapper {
  position: relative;
  display: flex;
  align-items: center;
}

.amount-input {
  padding-right: 70px !important;
}

.amount-controls {
  position: absolute;
  right: 8px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.amount-btn {
  background: linear-gradient(135deg, #6366f1, #4f46e5);
  border: none;
  border-radius: 4px;
  width: 24px;
  height: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s ease;
  color: white;
}

.amount-btn:hover {
  background: linear-gradient(135deg, #4f46e5, #4338ca);
  transform: scale(1.05);
}

.amount-btn svg {
  width: 12px;
  height: 12px;
}

.korean-won-display {
  background: linear-gradient(135deg, rgba(16, 185, 129, 0.1), rgba(5, 150, 105, 0.1));
  border: 1px solid rgba(16, 185, 129, 0.3);
  border-radius: 8px;
  padding: 12px 16px;
  margin-top: 12px;
  text-align: center;
  font-weight: 600;
  font-size: 1.1rem;
  color: #10b981;
  background-color: rgba(16, 185, 129, 0.05);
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