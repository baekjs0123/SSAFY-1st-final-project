<template>
  <div class="stock-search">
    <div class="search-container">
      <h2>주식 검색</h2>
      <div class="search-input-group">
        <input
          v-model="searchQuery"
          @keyup.enter="searchStocks"
          type="text"
          placeholder="주식명 또는 심볼을 입력하세요 (예: 삼성전자, 005930)"
          class="search-input"
        />
        <button @click="searchStocks" :disabled="!searchQuery.trim()" class="search-btn">
          검색
        </button>
      </div>
    </div>

    <!-- 로딩 상태 -->
    <div v-if="loading" class="loading">
      <div class="spinner"></div>
      <p>검색 중...</p>
    </div>

    <!-- 검색 결과 -->
    <div v-if="searchResults.length > 0" class="search-results">
      <h3>검색 결과 ({{ searchResults.length }}개)</h3>
      <div class="results-grid">
        <div
          v-for="stock in searchResults"
          :key="stock.symbol"
          @click="selectStock(stock)"
          class="stock-item"
        >
          <div class="stock-symbol">{{ stock.symbol }}</div>
          <div class="stock-name">{{ stock.description }}</div>
          <div class="stock-exchange">{{ stock.exchange }}</div>
          <div class="stock-source">{{ stock.source === 'api' ? 'API' : 'DB' }}</div>
        </div>
      </div>
    </div>

    <!-- 에러 메시지 -->
    <div v-if="error" class="error-message">
      <p>{{ error }}</p>
    </div>

    <!-- 선택된 주식 정보 -->
    <div v-if="selectedStock" class="selected-stock">
      <h3>선택된 주식</h3>
      <div class="stock-info">
        <div class="info-row">
          <span class="label">심볼:</span>
          <span class="value">{{ selectedStock.symbol }}</span>
        </div>
        <div class="info-row">
          <span class="label">회사명:</span>
          <span class="value">{{ selectedStock.description }}</span>
        </div>
        <div class="info-row">
          <span class="label">거래소:</span>
          <span class="value">{{ selectedStock.exchange }}</span>
        </div>
      </div>
      <button @click="getRecommendation" class="recommend-btn">
        AI 추천 받기
      </button>
    </div>
  </div>
</template>

<script>
import { ref, computed } from 'vue'
import { useStockStore } from '@/stores/stockStore'

export default {
  name: 'StockSearch',
  emits: ['stock-selected'],
  setup(props, { emit }) {
    const stockStore = useStockStore()
    
    const searchQuery = ref('')
    const searchResults = ref([])
    const selectedStock = ref(null)
    const loading = ref(false)
    const error = ref('')

    const searchStocks = async () => {
      if (!searchQuery.value.trim()) return

      loading.value = true
      error.value = ''
      
      try {
        const results = await stockStore.searchStocks(searchQuery.value.trim())
        searchResults.value = results
        
        if (results.length === 0) {
          error.value = '검색 결과가 없습니다.'
        }
      } catch (err) {
        error.value = err.message || '검색 중 오류가 발생했습니다.'
        searchResults.value = []
      } finally {
        loading.value = false
      }
    }

    const selectStock = (stock) => {
      selectedStock.value = stock
      emit('stock-selected', stock)
    }

    const getRecommendation = () => {
      if (selectedStock.value) {
        emit('get-recommendation', selectedStock.value)
      }
    }

    return {
      searchQuery,
      searchResults,
      selectedStock,
      loading,
      error,
      searchStocks,
      selectStock,
      getRecommendation
    }
  }
}
</script>

<style scoped>
.stock-search {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
}

.search-container h2 {
  color: #2c3e50;
  margin-bottom: 20px;
  text-align: center;
}

.search-input-group {
  display: flex;
  gap: 10px;
  margin-bottom: 30px;
}

.search-input {
  flex: 1;
  padding: 12px 16px;
  border: 2px solid #e1e8ed;
  border-radius: 8px;
  font-size: 16px;
  transition: border-color 0.3s;
}

.search-input:focus {
  outline: none;
  border-color: #3498db;
}

.search-btn {
  padding: 12px 24px;
  background: #3498db;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  cursor: pointer;
  transition: background-color 0.3s;
}

.search-btn:hover:not(:disabled) {
  background: #2980b9;
}

.search-btn:disabled {
  background: #bdc3c7;
  cursor: not-allowed;
}

.loading {
  text-align: center;
  padding: 40px;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #3498db;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 20px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.search-results h3 {
  color: #2c3e50;
  margin-bottom: 20px;
}

.results-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 15px;
}

.stock-item {
  padding: 15px;
  border: 1px solid #e1e8ed;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
  background: white;
}

.stock-item:hover {
  border-color: #3498db;
  box-shadow: 0 2px 8px rgba(52, 152, 219, 0.1);
  transform: translateY(-2px);
}

.stock-symbol {
  font-weight: bold;
  font-size: 18px;
  color: #2c3e50;
  margin-bottom: 5px;
}

.stock-name {
  color: #34495e;
  margin-bottom: 5px;
}

.stock-exchange {
  color: #7f8c8d;
  font-size: 14px;
  margin-bottom: 5px;
}

.stock-source {
  font-size: 12px;
  color: #95a5a6;
  text-align: right;
}

.error-message {
  text-align: center;
  padding: 20px;
  color: #e74c3c;
  background: #fdf2f2;
  border: 1px solid #f5c6cb;
  border-radius: 8px;
  margin: 20px 0;
}

.selected-stock {
  margin-top: 30px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  border: 1px solid #e9ecef;
}

.selected-stock h3 {
  color: #2c3e50;
  margin-bottom: 15px;
}

.stock-info {
  margin-bottom: 20px;
}

.info-row {
  display: flex;
  margin-bottom: 8px;
}

.label {
  font-weight: bold;
  width: 80px;
  color: #34495e;
}

.value {
  color: #2c3e50;
}

.recommend-btn {
  width: 100%;
  padding: 12px;
  background: #27ae60;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  font-weight: bold;
  cursor: pointer;
  transition: background-color 0.3s;
}

.recommend-btn:hover {
  background: #229954;
}
</style> 