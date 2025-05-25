<template>
  <div class="stock-recommendation">
    <!-- 사용자 프로필 입력 -->
    <div v-if="!recommendation && !loading" class="user-profile">
      <h3>투자 프로필 설정</h3>
      <div class="profile-form">
        <div class="form-group">
          <label>나이:</label>
          <input v-model.number="userProfile.age" type="number" min="18" max="100" />
        </div>
        <div class="form-group">
          <label>위험 성향:</label>
          <select v-model="userProfile.risk_tolerance">
            <option value="low">보수적</option>
            <option value="medium">중간</option>
            <option value="high">공격적</option>
          </select>
        </div>
        <div class="form-group">
          <label>투자 경험:</label>
          <select v-model="userProfile.experience_level">
            <option value="beginner">초보자</option>
            <option value="intermediate">중급자</option>
            <option value="advanced">고급자</option>
          </select>
        </div>
        <div class="form-group">
          <label>투자 기간:</label>
          <select v-model="userProfile.investment_horizon">
            <option value="short">단기 (1년 이하)</option>
            <option value="medium">중기 (1-3년)</option>
            <option value="long">장기 (3년 이상)</option>
          </select>
        </div>
        <button @click="getRecommendation" class="get-recommendation-btn">
          AI 추천 받기
        </button>
      </div>
    </div>

    <!-- 로딩 상태 -->
    <div v-if="loading" class="loading">
      <div class="spinner"></div>
      <p>AI가 분석 중입니다...</p>
      <p class="loading-detail">실시간 시세 조회 및 기술적 분석을 수행하고 있습니다.</p>
    </div>

    <!-- 추천 결과 -->
    <div v-if="recommendation" class="recommendation-result">
      <h3>AI 투자 추천</h3>
      
      <!-- 주식 기본 정보 -->
      <div class="stock-basic-info">
        <h4>{{ recommendation.symbol.description }} ({{ recommendation.symbol.symbol }})</h4>
        <div class="current-price">
          현재가: {{ formatPrice(recommendation.current_price) }}원
        </div>
      </div>

      <!-- 추천 가격 -->
      <div class="recommendation-prices">
        <div class="price-card buy-price">
          <h5>추천 매수가</h5>
          <div class="price">{{ formatPrice(recommendation.recommended_buy_price) }}원</div>
          <div class="price-diff">
            현재가 대비 {{ calculateDifference(recommendation.current_price, recommendation.recommended_buy_price) }}%
          </div>
        </div>
        
        <div class="price-card sell-price">
          <h5>추천 매도가</h5>
          <div class="price">{{ formatPrice(recommendation.recommended_sell_price) }}원</div>
          <div class="price-diff">
            현재가 대비 +{{ calculateDifference(recommendation.current_price, recommendation.recommended_sell_price) }}%
          </div>
        </div>
      </div>

      <!-- 신뢰도 및 분석 정보 -->
      <div class="analysis-info">
        <div class="confidence-score">
          <h5>신뢰도</h5>
          <div class="confidence-bar">
            <div 
              class="confidence-fill" 
              :style="{ width: (recommendation.confidence_score * 100) + '%' }"
            ></div>
          </div>
          <span>{{ Math.round(recommendation.confidence_score * 100) }}%</span>
        </div>

        <div class="analysis-details" v-if="recommendation.analysis_data">
          <h5>분석 근거</h5>
          <p v-if="recommendation.analysis_data.reasoning">
            {{ recommendation.analysis_data.reasoning }}
          </p>
          
          <div class="risk-info">
            <span class="risk-level" :class="recommendation.analysis_data.risk_level">
              위험도: {{ getRiskLevelText(recommendation.analysis_data.risk_level) }}
            </span>
            <span class="holding-period">
              권장 보유기간: {{ getHoldingPeriodText(recommendation.analysis_data.holding_period) }}
            </span>
          </div>
        </div>
      </div>

      <!-- 기술적 지표 요약 -->
      <div v-if="recommendation.analysis_data.stock_data_summary" class="technical-summary">
        <h5>기술적 지표 요약</h5>
        <div class="indicators">
          <div class="indicator" v-if="recommendation.analysis_data.stock_data_summary.rsi">
            <span class="label">RSI:</span>
            <span class="value">{{ recommendation.analysis_data.stock_data_summary.rsi }}</span>
          </div>
          <div class="indicator" v-if="recommendation.analysis_data.stock_data_summary.trend">
            <span class="label">추세:</span>
            <span class="value">{{ getTrendText(recommendation.analysis_data.stock_data_summary.trend) }}</span>
          </div>
          <div class="indicator" v-if="recommendation.analysis_data.stock_data_summary.volatility">
            <span class="label">변동성:</span>
            <span class="value">{{ recommendation.analysis_data.stock_data_summary.volatility.toFixed(2) }}</span>
          </div>
        </div>
      </div>

      <!-- 새로운 추천 받기 버튼 -->
      <button @click="resetRecommendation" class="new-recommendation-btn">
        새로운 추천 받기
      </button>
    </div>

    <!-- 에러 메시지 -->
    <div v-if="error" class="error-message">
      <h4>오류가 발생했습니다</h4>
      <p>{{ error }}</p>
      <button @click="resetRecommendation" class="retry-btn">다시 시도</button>
    </div>
  </div>
</template>

<script>
import { ref, reactive } from 'vue'
import { useStockStore } from '@/stores/stockStore'

export default {
  name: 'StockRecommendation',
  props: {
    selectedStock: {
      type: Object,
      required: true
    }
  },
  setup(props) {
    const stockStore = useStockStore()
    
    const loading = ref(false)
    const error = ref('')
    const recommendation = ref(null)
    
    const userProfile = reactive({
      age: 30,
      risk_tolerance: 'medium',
      experience_level: 'beginner',
      investment_horizon: 'medium'
    })

    const getRecommendation = async () => {
      loading.value = true
      error.value = ''
      
      try {
        const symbol = `${props.selectedStock.symbol}:${props.selectedStock.exchange}`
        const result = await stockStore.getRecommendation(symbol, userProfile)
        recommendation.value = result
      } catch (err) {
        error.value = err.message || '추천을 받는 중 오류가 발생했습니다.'
      } finally {
        loading.value = false
      }
    }

    const resetRecommendation = () => {
      recommendation.value = null
      error.value = ''
    }

    const formatPrice = (price) => {
      return new Intl.NumberFormat('ko-KR').format(Math.round(price))
    }

    const calculateDifference = (currentPrice, targetPrice) => {
      const diff = ((targetPrice - currentPrice) / currentPrice) * 100
      return Math.abs(diff).toFixed(1)
    }

    const getRiskLevelText = (level) => {
      const levels = {
        low: '낮음',
        medium: '보통',
        high: '높음'
      }
      return levels[level] || level
    }

    const getHoldingPeriodText = (period) => {
      const periods = {
        short: '단기',
        medium: '중기',
        long: '장기'
      }
      return periods[period] || period
    }

    const getTrendText = (trend) => {
      const trends = {
        strong_uptrend: '강한 상승',
        uptrend: '상승',
        neutral: '중립',
        downtrend: '하락',
        strong_downtrend: '강한 하락'
      }
      return trends[trend] || trend
    }

    return {
      loading,
      error,
      recommendation,
      userProfile,
      getRecommendation,
      resetRecommendation,
      formatPrice,
      calculateDifference,
      getRiskLevelText,
      getHoldingPeriodText,
      getTrendText
    }
  }
}
</script>

<style scoped>
.stock-recommendation {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
}

.user-profile {
  background: #f8f9fa;
  padding: 25px;
  border-radius: 12px;
  border: 1px solid #e9ecef;
  margin-bottom: 30px;
}

.user-profile h3 {
  color: #2c3e50;
  margin-bottom: 20px;
  text-align: center;
}

.profile-form {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
}

.form-group {
  display: flex;
  flex-direction: column;
}

.form-group label {
  font-weight: bold;
  color: #34495e;
  margin-bottom: 8px;
}

.form-group input,
.form-group select {
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 14px;
}

.get-recommendation-btn {
  grid-column: 1 / -1;
  padding: 15px;
  background: #3498db;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  font-weight: bold;
  cursor: pointer;
  transition: background-color 0.3s;
  margin-top: 10px;
}

.get-recommendation-btn:hover {
  background: #2980b9;
}

.loading {
  text-align: center;
  padding: 60px 20px;
}

.spinner {
  width: 50px;
  height: 50px;
  border: 5px solid #f3f3f3;
  border-top: 5px solid #3498db;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 20px;
}

.loading-detail {
  color: #7f8c8d;
  font-size: 14px;
  margin-top: 10px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.recommendation-result {
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

.recommendation-result h3 {
  background: #2c3e50;
  color: white;
  padding: 20px;
  margin: 0;
  text-align: center;
}

.stock-basic-info {
  padding: 20px;
  border-bottom: 1px solid #e9ecef;
  text-align: center;
}

.stock-basic-info h4 {
  color: #2c3e50;
  margin-bottom: 10px;
}

.current-price {
  font-size: 24px;
  font-weight: bold;
  color: #3498db;
}

.recommendation-prices {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0;
}

.price-card {
  padding: 25px;
  text-align: center;
}

.buy-price {
  background: #e8f5e8;
  border-right: 1px solid #e9ecef;
}

.sell-price {
  background: #fff3e0;
}

.price-card h5 {
  color: #2c3e50;
  margin-bottom: 15px;
  font-size: 16px;
}

.price-card .price {
  font-size: 28px;
  font-weight: bold;
  margin-bottom: 8px;
}

.buy-price .price {
  color: #27ae60;
}

.sell-price .price {
  color: #f39c12;
}

.price-diff {
  font-size: 14px;
  color: #7f8c8d;
}

.analysis-info {
  padding: 25px;
  border-bottom: 1px solid #e9ecef;
}

.confidence-score {
  margin-bottom: 20px;
}

.confidence-score h5 {
  color: #2c3e50;
  margin-bottom: 10px;
}

.confidence-bar {
  width: 100%;
  height: 20px;
  background: #ecf0f1;
  border-radius: 10px;
  overflow: hidden;
  margin-bottom: 8px;
}

.confidence-fill {
  height: 100%;
  background: linear-gradient(90deg, #e74c3c, #f39c12, #27ae60);
  transition: width 0.5s ease;
}

.analysis-details p {
  color: #34495e;
  line-height: 1.6;
  margin-bottom: 15px;
}

.risk-info {
  display: flex;
  gap: 20px;
  flex-wrap: wrap;
}

.risk-level,
.holding-period {
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 14px;
  font-weight: bold;
}

.risk-level.low {
  background: #d5f4e6;
  color: #27ae60;
}

.risk-level.medium {
  background: #fef9e7;
  color: #f39c12;
}

.risk-level.high {
  background: #fadbd8;
  color: #e74c3c;
}

.holding-period {
  background: #ebf3fd;
  color: #3498db;
}

.technical-summary {
  padding: 25px;
  border-bottom: 1px solid #e9ecef;
}

.technical-summary h5 {
  color: #2c3e50;
  margin-bottom: 15px;
}

.indicators {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 15px;
}

.indicator {
  display: flex;
  justify-content: space-between;
  padding: 10px;
  background: #f8f9fa;
  border-radius: 6px;
}

.indicator .label {
  font-weight: bold;
  color: #34495e;
}

.indicator .value {
  color: #2c3e50;
}

.new-recommendation-btn,
.retry-btn {
  width: 100%;
  padding: 15px;
  background: #95a5a6;
  color: white;
  border: none;
  border-radius: 0 0 12px 12px;
  font-size: 16px;
  cursor: pointer;
  transition: background-color 0.3s;
}

.new-recommendation-btn:hover,
.retry-btn:hover {
  background: #7f8c8d;
}

.error-message {
  text-align: center;
  padding: 40px;
  background: #fdf2f2;
  border: 1px solid #f5c6cb;
  border-radius: 12px;
  color: #e74c3c;
}

.error-message h4 {
  margin-bottom: 15px;
}

.retry-btn {
  margin-top: 20px;
  background: #e74c3c;
  border-radius: 8px;
}

.retry-btn:hover {
  background: #c0392b;
}

@media (max-width: 768px) {
  .recommendation-prices {
    grid-template-columns: 1fr;
  }
  
  .buy-price {
    border-right: none;
    border-bottom: 1px solid #e9ecef;
  }
  
  .profile-form {
    grid-template-columns: 1fr;
  }
}
</style> 