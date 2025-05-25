<template>
  <div class="stock-recommendations-view">
    <!-- 헤더 -->
    <div class="header">
      <h1>AI 주식 투자 추천</h1>
      <p class="subtitle">실시간 데이터와 AI 분석을 통한 개인 맞춤형 투자 추천</p>
    </div>

    <!-- 구독 상태 표시 -->
    <div v-if="stockStore.subscriptionStatus" class="subscription-status">
      <div v-if="stockStore.isSubscribed" class="subscription-active">
        <div class="status-info">
          <span class="status-badge active">구독 중</span>
          <span class="subscription-type">{{ getSubscriptionTypeText(stockStore.subscriptionStatus.subscription_type) }}</span>
        </div>
        <div class="api-usage">
          <span>남은 API 호출: {{ stockStore.apiCallsRemaining }}/{{ stockStore.subscriptionStatus.api_calls_limit }}</span>
          <div class="usage-bar">
            <div 
              class="usage-fill" 
              :style="{ width: getUsagePercentage() + '%' }"
            ></div>
          </div>
        </div>
      </div>
      <div v-else class="subscription-inactive">
        <span class="status-badge inactive">구독 필요</span>
        <p>주식 추천 서비스를 이용하려면 구독이 필요합니다.</p>
        <button @click="showSubscriptionPlans" class="subscribe-btn">구독하기</button>
      </div>
    </div>

    <!-- 메인 컨텐츠 -->
    <div class="main-content">
      <!-- 주식 검색 -->
      <div class="search-section">
        <StockSearch 
          @stock-selected="onStockSelected"
          @get-recommendation="onGetRecommendation"
        />
      </div>

      <!-- 추천 결과 -->
      <div v-if="selectedStock" class="recommendation-section">
        <StockRecommendation 
          :selected-stock="selectedStock"
          :key="selectedStock.symbol"
        />
      </div>
    </div>

    <!-- 추천 이력 -->
    <div v-if="stockStore.recommendations.length > 0" class="history-section">
      <h2>최근 추천 이력</h2>
      <div class="recommendations-grid">
        <div 
          v-for="recommendation in stockStore.recommendations.slice(0, 6)" 
          :key="recommendation.id"
          class="recommendation-card"
        >
          <div class="card-header">
            <h4>{{ recommendation.symbol.description }}</h4>
            <span class="symbol">{{ recommendation.symbol.symbol }}</span>
          </div>
          <div class="card-content">
            <div class="price-info">
              <div class="current-price">
                현재가: {{ formatPrice(recommendation.current_price) }}원
              </div>
              <div class="recommended-prices">
                <span class="buy-price">매수: {{ formatPrice(recommendation.recommended_buy_price) }}원</span>
                <span class="sell-price">매도: {{ formatPrice(recommendation.recommended_sell_price) }}원</span>
              </div>
            </div>
            <div class="card-footer">
              <span class="confidence">신뢰도: {{ Math.round(recommendation.confidence_score * 100) }}%</span>
              <span class="date">{{ formatDate(recommendation.requested_at) }}</span>
            </div>
          </div>
        </div>
      </div>
      <button v-if="stockStore.recommendations.length > 6" @click="showAllHistory" class="show-more-btn">
        더 보기
      </button>
    </div>

    <!-- 구독 플랜 모달 -->
    <div v-if="showSubscriptionModal" class="modal-overlay" @click="closeSubscriptionModal">
      <div class="modal-content" @click.stop>
        <h3>구독 플랜 선택</h3>
        <div class="subscription-plans">
          <div class="plan-card">
            <h4>Basic</h4>
            <div class="price">월 9,900원</div>
            <ul class="features">
              <li>월 100회 API 호출</li>
              <li>기본 AI 분석</li>
              <li>실시간 시세</li>
            </ul>
            <button class="select-plan-btn">선택하기</button>
          </div>
          <div class="plan-card premium">
            <h4>Premium</h4>
            <div class="price">월 29,900원</div>
            <ul class="features">
              <li>월 500회 API 호출</li>
              <li>고급 AI 분석</li>
              <li>실시간 시세</li>
              <li>기술적 지표 분석</li>
            </ul>
            <button class="select-plan-btn">선택하기</button>
          </div>
          <div class="plan-card">
            <h4>Enterprise</h4>
            <div class="price">월 99,900원</div>
            <ul class="features">
              <li>월 2000회 API 호출</li>
              <li>프리미엄 AI 분석</li>
              <li>실시간 시세</li>
              <li>모든 기술적 지표</li>
              <li>우선 지원</li>
            </ul>
            <button class="select-plan-btn">선택하기</button>
          </div>
        </div>
        <button @click="closeSubscriptionModal" class="close-modal-btn">닫기</button>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useStockStore } from '@/stores/stockStore'
import { useAuthStore } from '@/stores/authStore'
import StockSearch from '@/components/StockSearch.vue'
import StockRecommendation from '@/components/StockRecommendation.vue'

export default {
  name: 'StockRecommendationsView',
  components: {
    StockSearch,
    StockRecommendation
  },
  setup() {
    const stockStore = useStockStore()
    const authStore = useAuthStore()
    
    const selectedStock = ref(null)
    const showSubscriptionModal = ref(false)

    onMounted(async () => {
      // 인증 토큰이 있으면 스토어 초기화
      if (authStore.token) {
        await stockStore.initialize(authStore.token)
      }
      
      // 추천 이력 로드
      if (stockStore.isSubscribed) {
        try {
          await stockStore.getRecommendationHistory()
        } catch (err) {
          console.warn('추천 이력 로드 실패:', err.message)
        }
      }
    })

    const onStockSelected = (stock) => {
      selectedStock.value = stock
      stockStore.setSelectedStock(stock)
    }

    const onGetRecommendation = (stock) => {
      selectedStock.value = stock
      stockStore.setSelectedStock(stock)
    }

    const getSubscriptionTypeText = (type) => {
      const types = {
        basic: 'Basic',
        premium: 'Premium',
        enterprise: 'Enterprise'
      }
      return types[type] || type
    }

    const getUsagePercentage = () => {
      if (!stockStore.subscriptionStatus) return 0
      const used = stockStore.subscriptionStatus.api_calls_limit - stockStore.apiCallsRemaining
      return (used / stockStore.subscriptionStatus.api_calls_limit) * 100
    }

    const formatPrice = (price) => {
      return new Intl.NumberFormat('ko-KR').format(Math.round(price))
    }

    const formatDate = (dateString) => {
      return new Date(dateString).toLocaleDateString('ko-KR', {
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    }

    const showSubscriptionPlans = () => {
      showSubscriptionModal.value = true
    }

    const closeSubscriptionModal = () => {
      showSubscriptionModal.value = false
    }

    const showAllHistory = () => {
      // 추천 이력 전체 보기 페이지로 이동
      // 라우터 구현 필요
      console.log('Show all history')
    }

    return {
      stockStore,
      selectedStock,
      showSubscriptionModal,
      onStockSelected,
      onGetRecommendation,
      getSubscriptionTypeText,
      getUsagePercentage,
      formatPrice,
      formatDate,
      showSubscriptionPlans,
      closeSubscriptionModal,
      showAllHistory
    }
  }
}
</script>

<style scoped>
.stock-recommendations-view {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.header {
  text-align: center;
  margin-bottom: 40px;
}

.header h1 {
  color: #2c3e50;
  font-size: 2.5rem;
  margin-bottom: 10px;
}

.subtitle {
  color: #7f8c8d;
  font-size: 1.1rem;
}

.subscription-status {
  background: white;
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 30px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.subscription-active {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 20px;
}

.status-info {
  display: flex;
  align-items: center;
  gap: 15px;
}

.status-badge {
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 14px;
  font-weight: bold;
}

.status-badge.active {
  background: #d5f4e6;
  color: #27ae60;
}

.status-badge.inactive {
  background: #fadbd8;
  color: #e74c3c;
}

.subscription-type {
  color: #34495e;
  font-weight: bold;
}

.api-usage {
  display: flex;
  align-items: center;
  gap: 15px;
  min-width: 200px;
}

.usage-bar {
  flex: 1;
  height: 8px;
  background: #ecf0f1;
  border-radius: 4px;
  overflow: hidden;
}

.usage-fill {
  height: 100%;
  background: linear-gradient(90deg, #27ae60, #f39c12, #e74c3c);
  transition: width 0.3s ease;
}

.subscription-inactive {
  text-align: center;
}

.subscription-inactive p {
  color: #7f8c8d;
  margin: 10px 0;
}

.subscribe-btn {
  padding: 12px 24px;
  background: #3498db;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  cursor: pointer;
  transition: background-color 0.3s;
}

.subscribe-btn:hover {
  background: #2980b9;
}

.main-content {
  display: grid;
  grid-template-columns: 1fr;
  gap: 30px;
  margin-bottom: 40px;
}

.search-section,
.recommendation-section {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

.history-section {
  background: white;
  border-radius: 12px;
  padding: 30px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.history-section h2 {
  color: #2c3e50;
  margin-bottom: 25px;
  text-align: center;
}

.recommendations-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
  margin-bottom: 25px;
}

.recommendation-card {
  border: 1px solid #e9ecef;
  border-radius: 8px;
  padding: 20px;
  transition: transform 0.2s, box-shadow 0.2s;
}

.recommendation-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
}

.card-header h4 {
  color: #2c3e50;
  margin: 0;
  font-size: 16px;
}

.symbol {
  color: #7f8c8d;
  font-size: 14px;
  font-weight: bold;
}

.current-price {
  font-size: 18px;
  font-weight: bold;
  color: #3498db;
  margin-bottom: 10px;
}

.recommended-prices {
  display: flex;
  gap: 15px;
  margin-bottom: 15px;
}

.buy-price {
  color: #27ae60;
  font-size: 14px;
}

.sell-price {
  color: #f39c12;
  font-size: 14px;
}

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  color: #7f8c8d;
}

.confidence {
  font-weight: bold;
}

.show-more-btn {
  width: 100%;
  padding: 12px;
  background: #95a5a6;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  cursor: pointer;
  transition: background-color 0.3s;
}

.show-more-btn:hover {
  background: #7f8c8d;
}

/* 모달 스타일 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 12px;
  padding: 30px;
  max-width: 800px;
  width: 90%;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-content h3 {
  color: #2c3e50;
  text-align: center;
  margin-bottom: 30px;
}

.subscription-plans {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.plan-card {
  border: 2px solid #e9ecef;
  border-radius: 12px;
  padding: 25px;
  text-align: center;
  transition: border-color 0.3s, transform 0.2s;
}

.plan-card:hover {
  border-color: #3498db;
  transform: translateY(-2px);
}

.plan-card.premium {
  border-color: #f39c12;
  position: relative;
}

.plan-card.premium::before {
  content: '인기';
  position: absolute;
  top: -10px;
  left: 50%;
  transform: translateX(-50%);
  background: #f39c12;
  color: white;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: bold;
}

.plan-card h4 {
  color: #2c3e50;
  margin-bottom: 15px;
}

.price {
  font-size: 24px;
  font-weight: bold;
  color: #3498db;
  margin-bottom: 20px;
}

.features {
  list-style: none;
  padding: 0;
  margin-bottom: 25px;
}

.features li {
  padding: 8px 0;
  color: #34495e;
  border-bottom: 1px solid #f8f9fa;
}

.features li:last-child {
  border-bottom: none;
}

.select-plan-btn {
  width: 100%;
  padding: 12px;
  background: #3498db;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  cursor: pointer;
  transition: background-color 0.3s;
}

.select-plan-btn:hover {
  background: #2980b9;
}

.close-modal-btn {
  width: 100%;
  padding: 12px;
  background: #95a5a6;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  cursor: pointer;
  transition: background-color 0.3s;
}

.close-modal-btn:hover {
  background: #7f8c8d;
}

@media (max-width: 768px) {
  .subscription-active {
    flex-direction: column;
    align-items: stretch;
  }
  
  .api-usage {
    min-width: auto;
  }
  
  .recommendations-grid {
    grid-template-columns: 1fr;
  }
  
  .subscription-plans {
    grid-template-columns: 1fr;
  }
}
</style> 