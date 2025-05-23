<template>
  <div class="commodity-compare">
    <h2 class="title">현물 상품 비교</h2>

    <div class="content-container">
      <!-- 필터링 사이드바 -->
      <div class="sidebar">
        <div class="filter-box">
          <h3>검색 조건</h3>
          
          <div class="filter-item">
            <label for="commodity-select">금/은 선택하기</label>
            <select v-model="selectedCommodity" id="commodity-select" @change="onCommodityChange">
              <option value="gold">금 (Gold)</option>
              <option value="silver">은 (Silver)</option>
            </select>
          </div>
          
          <div class="filter-item">
            <label for="start-date">시작일:</label>
            <div class="date-input">
              <input 
                type="date" 
                v-model="startDate" 
                id="start-date"
                @change="onDateChange"
              >
            </div>
          </div>
          
          <div class="filter-item">
            <label for="end-date">종료일:</label>
            <div class="date-input">
              <input 
                type="date" 
                v-model="endDate" 
                id="end-date"
                @change="onDateChange"
              >
            </div>
          </div>
          
          <div class="filter-item">
            <button @click="resetFilters" class="reset-btn">필터 초기화</button>
          </div>
        </div>

        <div class="info-box">
          <div v-if="currentPriceInfo" class="price-info">
            <h4>{{ commodityLabel }} 가격 정보</h4>
            <p><strong>현재 가격:</strong> ${{ currentPriceInfo.price.toFixed(2) }}</p>
            <p><strong>날짜:</strong> {{ currentPriceInfo.date }}</p>
            <p class="change" :class="{'price-up': isPriceUp, 'price-down': !isPriceUp}">
              <strong>변동:</strong> {{ priceChange }} ({{ priceChangePercent }}%)
            </p>
          </div>
        </div>
      </div>

      <!-- 메인 콘텐츠 영역 -->
      <div class="main-content">
        <!-- 로딩 표시 -->
        <div v-if="loading" class="loading">
          데이터를 불러오는 중입니다...
        </div>

        <!-- API 에러 표시 -->
        <div v-else-if="apiError" class="error-message">
          <p>데이터를 불러오는 중 오류가 발생했습니다.</p>
          <p class="error-detail">{{ apiError }}</p>
        </div>

        <!-- 차트 영역 -->
        <div v-else class="chart-container">
          <div class="chart-header">
            <h3>{{ commodityLabel }} 가격 변동 추이</h3>
            <p class="date-range">{{ formatDateRange }}</p>
          </div>
          <div class="chart-wrapper" :style="{ visibility: chartReady ? 'visible' : 'hidden' }">
            <canvas 
              ref="chartCanvas" 
              :key="chartKey"
              v-show="chartReady"
            ></canvas>
          </div>
          
          <!-- 데이터 없음 표시 -->
          <div v-if="filteredData.length === 0 && !loading" class="no-data-overlay">
            <p>선택한 기간에 표시할 데이터가 없습니다.</p>
            <button @click="resetFilters" class="reset-filters-btn">모든 기간 보기</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, watch, nextTick, onUnmounted } from 'vue';
import Chart from 'chart.js/auto';
import axios from 'axios';

export default {
  name: 'CommodityCompareView',
  
  setup() {
    // 상태 정의
    const loading = ref(true);
    const selectedCommodity = ref('gold');
    const startDate = ref('');
    const endDate = ref('');
    const chartInstance = ref(null);
    const chartCanvas = ref(null);
    const goldData = ref([]);
    const silverData = ref([]);
    const filteredData = ref([]);
    const currentPriceInfo = ref(null);
    const apiError = ref(null);
    const chartReady = ref(false);
    const chartKey = ref(0); // 차트 재생성을 위한 키

    // 계산된 속성
    const commodityLabel = computed(() => {
      return selectedCommodity.value === 'gold' ? '금 (Gold)' : '은 (Silver)';
    });

    const formatDateRange = computed(() => {
      if (startDate.value && endDate.value) {
        return `${formatDate(startDate.value)} ~ ${formatDate(endDate.value)}`;
      } else if (startDate.value) {
        return `${formatDate(startDate.value)} 이후`;
      } else if (endDate.value) {
        return `${formatDate(endDate.value)} 이전`;
      } else {
        return '전체 기간';
      }
    });

    const isPriceUp = computed(() => {
      if (!currentPriceInfo.value || filteredData.value.length < 2) return true;
      const lastIndex = filteredData.value.length - 1;
      const lastPrice = filteredData.value[lastIndex].price;
      const prevPrice = filteredData.value[lastIndex - 1].price;
      return lastPrice >= prevPrice;
    });

    const priceChange = computed(() => {
      if (!currentPriceInfo.value || filteredData.value.length < 2) return '0';
      const lastIndex = filteredData.value.length - 1;
      const lastPrice = filteredData.value[lastIndex].price;
      const firstPrice = filteredData.value[0].price;
      const change = lastPrice - firstPrice;
      return change >= 0 ? `+$${change.toFixed(2)}` : `-$${Math.abs(change).toFixed(2)}`;
    });

    const priceChangePercent = computed(() => {
      if (!currentPriceInfo.value || filteredData.value.length < 2) return '0';
      const lastIndex = filteredData.value.length - 1;
      const lastPrice = filteredData.value[lastIndex].price;
      const firstPrice = filteredData.value[0].price;
      const changePercent = ((lastPrice - firstPrice) / firstPrice) * 100;
      return changePercent.toFixed(2);
    });

    // 메소드
    const formatDate = (dateString) => {
      const date = new Date(dateString);
      return `${date.getFullYear()}.${String(date.getMonth() + 1).padStart(2, '0')}.${String(date.getDate()).padStart(2, '0')}`;
    };

    const resetFilters = () => {
      startDate.value = '';
      endDate.value = '';
      filterAndUpdateChart();
    };

    // 안전한 차트 제거 함수
    const safelyDestroyChart = () => {
      if (chartInstance.value) {
        try {
          // 애니메이션 중지
          chartInstance.value.stop();
          // 차트 제거
          chartInstance.value.destroy();
        } catch (error) {
          console.warn('차트 제거 중 오류 (무시됨):', error);
        } finally {
          chartInstance.value = null;
        }
      }
    };

    // 샘플 데이터 생성
    const generateMockData = (type, count) => {
      console.warn(`${type} API 실패로 샘플 데이터 사용`);
      const today = new Date();
      const data = [];
      
      let basePrice = type === 'gold' ? 2000 : 25;
      let volatility = type === 'gold' ? 20 : 1;
      
      for (let i = count; i >= 0; i--) {
        const date = new Date(today);
        date.setDate(today.getDate() - i);
        
        const change = (Math.random() - 0.5) * volatility;
        basePrice += change;
        if (basePrice < 0) basePrice = Math.abs(basePrice);
        
        data.push({
          date: date.toISOString().split('T')[0],
          price: parseFloat(basePrice.toFixed(2))
        });
      }
      
      return data;
    };

    // 데이터 필터링
    const filterDataByDateRange = () => {
      const data = selectedCommodity.value === 'gold' ? goldData.value : silverData.value;
      
      if (!startDate.value && !endDate.value) {
        return data;
      }
      
      return data.filter(item => {
        const itemDate = new Date(item.date);
        const start = startDate.value ? new Date(startDate.value) : new Date(0);
        const end = endDate.value ? new Date(endDate.value) : new Date(8640000000000000);
        
        return itemDate >= start && itemDate <= end;
      });
    };

    // 차트 데이터 업데이트 및 렌더링
    const filterAndUpdateChart = async () => {
      // 데이터 필터링
      filteredData.value = filterDataByDateRange();
      
      // 현재 가격 정보 업데이트
      if (filteredData.value.length > 0) {
        currentPriceInfo.value = {
          price: filteredData.value[filteredData.value.length - 1].price,
          date: formatDate(filteredData.value[filteredData.value.length - 1].date)
        };
      } else {
        currentPriceInfo.value = null;
      }
      
      // 차트 렌더링
      await renderChart();
    };

    // 안전한 차트 렌더링
    const renderChart = async () => {
      // 기존 차트 완전 제거
      safelyDestroyChart();
      chartReady.value = false;
      
      // 데이터가 없으면 종료
      if (filteredData.value.length === 0) {
        return;
      }

      // DOM 준비 대기
      await nextTick();
      
      // 약간의 지연 후 차트 생성 (DOM이 완전히 준비될 시간 확보)
      setTimeout(async () => {
        try {
          // 캔버스 요소 확인
          if (!chartCanvas.value) {
            console.warn('캔버스 요소가 준비되지 않았습니다.');
            return;
          }

          // 2D 컨텍스트 확인
          const ctx = chartCanvas.value.getContext('2d');
          if (!ctx) {
            console.warn('캔버스 컨텍스트를 가져올 수 없습니다.');
            return;
          }

          // 차트 데이터 준비
          const labels = filteredData.value.map(item => formatDate(item.date));
          const prices = filteredData.value.map(item => item.price);
          
          // 차트 색상 설정
          const isGold = selectedCommodity.value === 'gold';
          const color = isGold ? 'rgba(255, 215, 0, 1)' : 'rgba(192, 192, 192, 1)';
          const backgroundColor = isGold ? 'rgba(255, 215, 0, 0.2)' : 'rgba(192, 192, 192, 0.2)';
          
          // 데이터셋 설정
          const datasetConfig = {
            label: `${commodityLabel.value} 가격 (USD)`,
            data: prices,
            borderColor: color,
            backgroundColor: backgroundColor,
            borderWidth: 2,
            tension: 0.3,
            pointRadius: 0,
            pointHoverRadius: 5,
            fill: false
          };
          
          // 차트 생성
          chartInstance.value = new Chart(ctx, {
            type: 'line',
            data: {
              labels: labels,
              datasets: [datasetConfig]
            },
            options: {
              responsive: true,
              maintainAspectRatio: false,
              animation: {
                duration: 0 // 애니메이션 비활성화로 DOM 오류 방지
              },
              plugins: {
                legend: {
                  position: 'top',
                },
                tooltip: {
                  mode: 'index',
                  intersect: false,
                  callbacks: {
                    label: function(context) {
                      return `${context.dataset.label}: $${context.raw.toFixed(2)}`;
                    }
                  }
                }
              },
              scales: {
                x: {
                  ticks: {
                    maxTicksLimit: 10
                  },
                  grid: {
                    display: false
                  }
                },
                y: {
                  ticks: {
                    callback: function(value) {
                      return '$' + value.toFixed(2);
                    }
                  },
                  grid: {
                    color: 'rgba(200, 200, 200, 0.2)'
                  }
                }
              }
            }
          });
          
          chartReady.value = true;
          console.log(`${selectedCommodity.value} 차트 렌더링 완료: ${prices.length}개 데이터 포인트`);
          
        } catch (error) {
          console.error('차트 렌더링 중 오류:', error);
          chartReady.value = false;
        }
      }, 200);
    };

    // 상품 데이터 로드
    const fetchCommodityData = async () => {
      loading.value = true;
      apiError.value = null;
      chartReady.value = false;
      
      try {
        // 이미 해당 타입의 데이터가 있는지 확인
        const dataExists = selectedCommodity.value === 'gold' 
                          ? goldData.value.length > 0 
                          : silverData.value.length > 0;
        
        // 데이터가 없으면 API 호출
        if (!dataExists) {
          console.log(`${selectedCommodity.value} 데이터 로드 시작`);
          
          const response = await axios.get(`/finance/commodity-prices/`, {
            params: { type: selectedCommodity.value }
          });
          
          if (response.data && response.data.data && response.data.data.length > 0) {
            const formattedData = response.data.data.map(item => ({
              date: item.Date,
              price: parseFloat(item.Price || 0)
            }));
            
            // 날짜 순으로 정렬
            formattedData.sort((a, b) => new Date(a.date) - new Date(b.date));
            
            if (selectedCommodity.value === 'gold') {
              goldData.value = formattedData;
            } else {
              silverData.value = formattedData;
            }
            
            console.log(`${selectedCommodity.value} 데이터 로드 완료: ${formattedData.length}개 항목`);
          } else {
            throw new Error('API에서 유효한 데이터를 반환하지 않았습니다');
          }
        } else {
          console.log(`캐시된 ${selectedCommodity.value} 데이터 사용`);
        }
        
      } catch (error) {
        console.error('데이터 로드 중 오류:', error);
        apiError.value = error.response?.data?.error || error.message || '데이터를 불러오는 중 오류가 발생했습니다.';
        
        // API 실패 시 샘플 데이터 생성
        if (selectedCommodity.value === 'gold' && goldData.value.length === 0) {
          goldData.value = generateMockData('gold', 200);
        } else if (selectedCommodity.value === 'silver' && silverData.value.length === 0) {
          silverData.value = generateMockData('silver', 200);
        }
      }
      
      // 로딩 완료
      loading.value = false;
      
      // 차트 업데이트
      await nextTick();
      setTimeout(() => {
        filterAndUpdateChart();
      }, 100);
    };

    // 이벤트 핸들러
    const onCommodityChange = async () => {
      console.log(`상품 변경: ${selectedCommodity.value}`);
      
      // 기존 차트 완전 제거
      safelyDestroyChart();
      chartReady.value = false;
      chartKey.value++; // 캔버스 요소 재생성
      
      // 새 데이터 로드
      await fetchCommodityData();
    };

    const onDateChange = () => {
      console.log('날짜 필터 변경됨');
      filterAndUpdateChart();
    };

    // 라이프사이클 훅
    onMounted(async () => {
      console.log('CommodityCompareView 마운트됨');
      await nextTick();
      fetchCommodityData();
    });

    onUnmounted(() => {
      console.log('CommodityCompareView 언마운트됨');
      safelyDestroyChart();
    });

    return {
      loading,
      selectedCommodity,
      startDate,
      endDate,
      chartCanvas,
      currentPriceInfo,
      commodityLabel,
      formatDateRange,
      isPriceUp,
      priceChange,
      priceChangePercent,
      resetFilters,
      onCommodityChange,
      onDateChange,
      apiError,
      filteredData,
      chartReady,
      chartKey
    };
  }
};
</script>

<style scoped>
.commodity-compare {
  padding: 20px;
  max-width: 1400px;
  margin: 0 auto;
  position: relative;
  z-index: 1;
  background-color: white;
  border-radius: 15px;
  box-shadow: 0 5px 20px rgba(0, 0, 0, 0.1);
}

.title {
  text-align: center;
  margin-bottom: 30px;
  font-size: 28px;
  font-weight: 700;
  background: linear-gradient(to right, var(--primary), var(--secondary));
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  display: inline-block;
  width: 100%;
}

.content-container {
  display: flex;
  gap: 20px;
}

.sidebar {
  width: 300px;
  flex-shrink: 0;
  position: sticky;
  top: 90px;
  height: fit-content;
  align-self: flex-start;
}

.filter-box, .info-box {
  background-color: white;
  border-radius: 10px;
  padding: 20px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
  border: 1px solid rgba(99, 102, 241, 0.2);
  margin-bottom: 20px;
}

.filter-box h3, .info-box h4 {
  margin-top: 0;
  margin-bottom: 15px;
  color: #333;
  font-size: 18px;
  border-bottom: 1px solid rgba(99, 102, 241, 0.3);
  padding-bottom: 10px;
}

.filter-item {
  margin-bottom: 15px;
}

.filter-item label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
  color: #555;
}

.filter-item select, 
.filter-item input,
.date-input input {
  width: 100%;
  padding: 10px;
  border: 1px solid rgba(99, 102, 241, 0.2);
  background-color: #f9f9ff;
  color: #333;
  border-radius: 5px;
  font-size: 14px;
  box-sizing: border-box;
  transition: all 0.3s ease;
}

.filter-item select:focus,
.filter-item input:focus,
.date-input input:focus {
  border-color: var(--primary);
  outline: none;
  box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.2);
}

.date-input {
  display: flex;
  gap: 5px;
  flex-wrap: nowrap;
  width: 100%;
  align-items: center;
}

.reset-btn {
  width: 100%;
  background-color: #f3f4f6;
  color: #374151;
  border: 1px solid #d1d5db;
  border-radius: 5px;
  padding: 10px 15px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.3s ease;
}

.reset-btn:hover {
  background-color: #e5e7eb;
}

.price-info {
  margin-top: 5px;
}

.price-info p {
  margin: 8px 0;
  display: flex;
  justify-content: space-between;
  font-size: 15px;
}

.price-info strong {
  font-weight: 600;
  color: #333;
}

.change {
  display: flex;
  align-items: center;
  font-weight: 500;
}

.price-up {
  color: #16a34a;
}

.price-down {
  color: #dc2626;
}

.main-content {
  flex-grow: 1;
  min-width: 0;
}

.loading {
  text-align: center;
  padding: 50px;
  font-size: 18px;
  color: #666;
  background-color: #f9fafb;
  border-radius: 10px;
  border: 1px dashed #d1d5db;
}

.chart-container {
  background: white;
  border-radius: 10px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
  padding: 20px;
  border: 1px solid rgba(99, 102, 241, 0.1);
  position: relative;
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.chart-header h3 {
  font-size: 20px;
  color: #333;
  margin: 0;
}

.date-range {
  color: #666;
  font-size: 14px;
}

.chart-wrapper {
  height: 500px;
  position: relative;
}

.error-message {
  text-align: center;
  padding: 40px;
  font-size: 18px;
  color: #dc2626;
  background-color: #fef2f2;
  border-radius: 10px;
  border: 1px solid #fecaca;
}

.error-detail {
  margin-top: 10px;
  font-size: 14px;
  color: #666;
  word-break: break-word;
}

.no-data-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(255, 255, 255, 0.8);
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  border-radius: 10px;
  z-index: 10;
}

.no-data-overlay p {
  margin-bottom: 15px;
  font-size: 18px;
  color: #666;
  text-align: center;
}

.reset-filters-btn {
  background-color: #f3f4f6;
  color: #374151;
  border: 1px solid #d1d5db;
  border-radius: 5px;
  padding: 10px 15px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.3s ease;
}

.reset-filters-btn:hover {
  background-color: #e5e7eb;
}

@media (max-width: 768px) {
  .content-container {
    flex-direction: column;
  }
  
  .sidebar {
    width: 100%;
    position: relative;
    top: 0;
  }
  
  .chart-wrapper {
    height: 300px;
  }
  
  .chart-header {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .chart-header h3 {
    margin-bottom: 10px;
  }
}
</style> 