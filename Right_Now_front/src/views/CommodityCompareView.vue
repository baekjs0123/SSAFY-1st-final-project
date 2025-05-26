<template>
  <div class="commodity-compare">
    <div class="main-container">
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

          <!-- 실시간 가격 정보 박스 -->
          <div class="realtime-price-box">
            <h4>{{ commodityLabel }} 실시간 가격 정보</h4>
            
            <div v-if="realtimeLoading" class="loading-small">
              실시간 가격 업데이트 중...
            </div>
            
            <div v-else-if="realtimePrice" class="price-info">
              <!-- 현재 가격 -->
              <div class="current-price-section">
                <div class="price-label">현재 가격:</div>
                <div class="price-value">${{ realtimePrice ? realtimePrice.toFixed(2) : '0.00' }}</div>
                <div class="price-unit">USD/T.oz</div>
              </div>
              
              <!-- 마지막 업데이트 -->
              <div class="last-update-section">
                <span>마지막 업데이트: {{ lastUpdated }}</span>
              </div>
              
              <!-- 변동 정보 -->
              <div v-if="priceChangeData" class="price-change-info">
                <h5>{{ priceChangeData.is_default_date ? '최근 데이터' : priceChangeData.start_date }} 대비 변동</h5>
                <div class="change-details">
                  <div class="change-row">
                    <span class="change-label">시작일 가격:</span>
                    <span class="change-value">${{ priceChangeData.start_price.toFixed(2) }}</span>
                  </div>
                  <div class="change-row">
                    <span class="change-label">변동 금액:</span>
                    <span class="change-value" :class="{'price-up': priceChangeData.is_increase, 'price-down': !priceChangeData.is_increase}">
                      {{ priceChangeData.is_increase ? '+' : '' }}${{ priceChangeData.price_change.toFixed(2) }}
                    </span>
                  </div>
                  <div class="change-row">
                    <span class="change-label">변동률:</span>
                    <span class="change-value" :class="{'price-up': priceChangeData.is_increase, 'price-down': !priceChangeData.is_increase}">
                      {{ priceChangeData.is_increase ? '+' : '' }}{{ priceChangeData.price_change_percent.toFixed(2) }}%
                    </span>
                  </div>
                </div>
                <!-- 자동 업데이트 컨트롤 -->

                <div class="filter-item">
                  <button @click="toggleAutoRefresh" class="reset-btn mt-3">
                    {{ autoRefreshEnabled ? '자동 업데이트 중지' : '자동 업데이트 시작' }}
                  </button>
                </div>
              </div>
            </div>
            
            <div v-else-if="realtimeError" class="error-message-small">
              <p>실시간 가격 조회 실패</p>
              <p class="error-detail">{{ realtimeError }}</p>
              <button @click="fetchRealtimePrice" class="retry-btn-small">다시 시도</button>
            </div>
          </div>
          
      </div>

        <!-- 메인 콘텐츠 영역 -->
        <div class="main-content">
          <!-- 차트 영역 (항상 DOM에 존재) -->
          <div class="chart-container">
            <div class="chart-header">
              <h3>{{ commodityLabel }} 가격 변동 추이</h3>
            </div>
          
          <!-- 차트 래퍼 (항상 존재) -->
          <div class="chart-wrapper">
            <!-- 캔버스는 항상 DOM에 존재 -->
            <canvas 
              ref="chartCanvas" 
              :key="chartKey"
              style="width: 100%; height: 420px; max-height: 420px;"
            ></canvas>
          </div>
          
          <!-- 오버레이들 -->
          <!-- 로딩 오버레이 -->
          <div v-if="loading" class="chart-overlay loading-overlay">
            <div class="loading">
              데이터를 불러오는 중입니다...
            </div>
          </div>

          <!-- API 에러 오버레이 -->
          <div v-else-if="apiError" class="chart-overlay error-overlay">
            <div class="error-message">
              <p>데이터를 불러오는 중 오류가 발생했습니다.</p>
              <p class="error-detail">{{ apiError }}</p>
            </div>
          </div>
          
          <!-- 데이터 없음 오버레이 -->
          <div v-else-if="filteredData.length === 0" class="chart-overlay no-data-overlay">
            <p>선택한 기간에 표시할 데이터가 없습니다.</p>
            <button @click="resetFilters" class="reset-filters-btn">모든 기간 보기</button>
          </div>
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

    // 실시간 가격 관련 상태
    const realtimePrice = ref(null);
    const realtimeLoading = ref(false);
    const realtimeError = ref(null);
    const lastUpdated = ref('');
    const priceChangeData = ref(null);
    const autoRefreshEnabled = ref(true);
    const refreshInterval = ref(null);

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

    const resetFilters = async () => {
      startDate.value = '';
      endDate.value = '';
      filterAndUpdateChart();
      
      // 필터 초기화 후 가격 변동 재계산
      await fetchPriceChange();
    };

    // 실시간 가격 조회
    const fetchRealtimePrice = async () => {
      realtimeLoading.value = true;
      realtimeError.value = null;
      
      try {
        const response = await axios.get('/finance/crawl-samsung-prices/');
        
        if (response.data.success) {
          const commodityData = response.data.data[selectedCommodity.value];
          realtimePrice.value = commodityData.price;
          lastUpdated.value = formatDateTime(response.data.timestamp);
          
          // 항상 가격 변동 계산 (시작일이 없으면 마지막 데이터 기준)
          await fetchPriceChange();
        } else {
          throw new Error(response.data.error || '가격 조회 실패');
        }
      } catch (error) {
        console.error('실시간 가격 조회 오류:', error);
        realtimeError.value = error.response?.data?.error || error.message || '가격 조회 중 오류가 발생했습니다.';
      } finally {
        realtimeLoading.value = false;
      }
    };

    // 가격 변동 계산
    const fetchPriceChange = async () => {
      try {
        const params = {
          type: selectedCommodity.value
        };
        
        // 시작일이 있으면 추가
        if (startDate.value) {
          params.start_date = startDate.value;
        }
        
        console.log('가격 변동 계산 시작:', params);
        
        const response = await axios.get('/finance/price-change/', {
          params: params
        });
        
        if (response.data.success) {
          priceChangeData.value = response.data.data;
          console.log('가격 변동 계산 완료:', response.data.data);
        }
      } catch (error) {
        console.error('가격 변동 계산 오류:', error);
        priceChangeData.value = null;
      }
    };

    // 날짜/시간 포맷팅
    const formatDateTime = (dateTimeString) => {
      const date = new Date(dateTimeString);
      return `${date.getFullYear()}.${String(date.getMonth() + 1).padStart(2, '0')}.${String(date.getDate()).padStart(2, '0')} ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`;
    };

    // 자동 업데이트 토글
    const toggleAutoRefresh = () => {
      autoRefreshEnabled.value = !autoRefreshEnabled.value;
      
      if (autoRefreshEnabled.value) {
        startAutoRefresh();
      } else {
        stopAutoRefresh();
      }
    };

    // 자동 업데이트 시작
    const startAutoRefresh = () => {
      if (refreshInterval.value) {
        clearInterval(refreshInterval.value);
      }
      
      refreshInterval.value = setInterval(() => {
        fetchRealtimePrice();
      }, 30000); // 30초마다 업데이트
    };

    // 자동 업데이트 중지
    const stopAutoRefresh = () => {
      if (refreshInterval.value) {
        clearInterval(refreshInterval.value);
        refreshInterval.value = null;
      }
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
      
      if (!data || data.length === 0) {
        return [];
      }
      
      // 종료일이 설정되지 않았으면 데이터의 마지막 날짜로 자동 설정
      let effectiveEndDate = endDate.value;
      if (!effectiveEndDate && data.length > 0) {
        const lastDate = data[data.length - 1].date;
        effectiveEndDate = lastDate;
      }
      
      if (!startDate.value && !effectiveEndDate) {
        return [...data]; // 원본 데이터 복사본 반환
      }
      
      return data.filter(item => {
        try {
          const itemDate = new Date(item.date);
          if (isNaN(itemDate.getTime())) {
            console.warn('Invalid date:', item.date);
            return false;
          }
          
          const start = startDate.value ? new Date(startDate.value) : new Date('1900-01-01');
          const end = effectiveEndDate ? new Date(effectiveEndDate) : new Date('2100-12-31');
          
          return itemDate >= start && itemDate <= end;
        } catch (error) {
          console.warn('Date filtering error:', error, item);
          return false;
        }
      });
    };

    // 차트 업데이트
    const updateCurrentPriceInfo = () => {
      if (filteredData.value.length > 0) {
        const latestData = filteredData.value[filteredData.value.length - 1];
        currentPriceInfo.value = {
          price: latestData.price,
          date: latestData.date
        };
      } else {
        currentPriceInfo.value = null;
      }
    };

    // 필터 및 차트 업데이트
    const filterAndUpdateChart = () => {
      console.log('filterAndUpdateChart 호출됨');
      filteredData.value = filterDataByDateRange();
      console.log('필터링된 데이터 수:', filteredData.value.length);
      updateCurrentPriceInfo();
      
      // 데이터가 있으면 차트 즉시 업데이트
      if (filteredData.value.length > 0) {
        updateChart();
      } else {
        console.warn('필터링된 데이터가 없습니다');
        chartReady.value = false;
      }
    };

        // 차트 생성/업데이트
    const updateChart = () => {
      console.log('updateChart 호출됨, 데이터 수:', filteredData.value.length);
      
      if (!chartCanvas.value) {
        console.error('차트 캔버스가 없습니다');
        return;
      }
      
      if (filteredData.value.length === 0) {
        console.warn('표시할 데이터가 없습니다');
        chartReady.value = false;
        return;
      }

      // 기존 차트가 있으면 데이터만 업데이트 (성능 개선)
      if (chartInstance.value && chartReady.value) {
        console.log('기존 차트 업데이트');
        try {
          const labels = filteredData.value.map(item => formatDate(item.date));
          const prices = filteredData.value.map(item => item.price);
          
          chartInstance.value.data.labels = labels;
          chartInstance.value.data.datasets[0].data = prices;
          chartInstance.value.data.datasets[0].label = `${commodityLabel.value} 가격 (USD)`;
          chartInstance.value.data.datasets[0].borderColor = selectedCommodity.value === 'gold' ? '#FFD700' : '#C0C0C0';
          chartInstance.value.data.datasets[0].pointBackgroundColor = selectedCommodity.value === 'gold' ? '#FFD700' : '#C0C0C0';
          chartInstance.value.data.datasets[0].pointBorderColor = selectedCommodity.value === 'gold' ? '#FFD700' : '#C0C0C0';
          chartInstance.value.options.plugins.title.text = `${commodityLabel.value} 가격 추이`;
          
          chartInstance.value.update('none'); // 애니메이션 없이 업데이트
          return;
        } catch (error) {
          console.error('차트 업데이트 중 오류:', error);
          // 오류 발생 시 새 차트 생성
        }
      }

      // 새 차트 생성
      console.log('새 차트 생성');
      safelyDestroyChart();

      try {
        const ctx = chartCanvas.value.getContext('2d');
        const labels = filteredData.value.map(item => formatDate(item.date));
        const prices = filteredData.value.map(item => item.price);
        
        console.log('차트 데이터:', { labels: labels.length, prices: prices.length });
        
        if (labels.length === 0 || prices.length === 0) {
          console.error('차트 데이터가 비어있습니다');
          return;
        }

              chartInstance.value = new Chart(ctx, {
        type: 'line',
        data: {
          labels: labels,
          datasets: [{
            label: `${commodityLabel.value} 가격 (USD)`,
            data: prices,
            borderColor: selectedCommodity.value === 'gold' ? '#FFD700' : '#C0C0C0',
            borderWidth: 2,
            fill: false,
            tension: 0.1,
            pointRadius: 0,
            pointHoverRadius: 4,
            pointBackgroundColor: selectedCommodity.value === 'gold' ? '#FFD700' : '#C0C0C0',
            pointBorderColor: selectedCommodity.value === 'gold' ? '#FFD700' : '#C0C0C0',
            pointBorderWidth: 1
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            title: {
              display: false
            },
            legend: {
              display: false
            },
            tooltip: {
              mode: 'index',
              intersect: false,
              backgroundColor: 'rgba(0, 0, 0, 0.8)',
              titleColor: 'white',
              bodyColor: 'white',
              borderColor: selectedCommodity.value === 'gold' ? '#FFD700' : '#C0C0C0',
              borderWidth: 1
            }
          },
          scales: {
            x: {
              title: {
                display: true,
                text: '날짜'
              },
              grid: {
                display: true,
                color: 'rgba(0, 0, 0, 0.05)',
                lineWidth: 1
              },
              ticks: {
                maxTicksLimit: 8
              }
            },
            y: {
              title: {
                display: true,
                text: '가격 (USD)'
              },
              grid: {
                display: true,
                color: 'rgba(0, 0, 0, 0.05)',
                lineWidth: 1
              }
            }
          },
          interaction: {
            intersect: false,
            mode: 'index'
          }
        }
      });

      chartReady.value = true;
      console.log('차트 생성 완료');
      
      } catch (error) {
        console.error('차트 생성 중 오류:', error);
        chartReady.value = false;
      }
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
          
          console.log('API 응답:', response.status, response.data);
          
          if (response.data && response.data.data && response.data.data.length > 0) {
            console.log('원본 데이터 샘플:', response.data.data.slice(0, 3));
            
            const formattedData = response.data.data.map(item => ({
              date: item.Date,
              price: parseFloat(item.Price || item.price || 0)
            }));
            
            console.log('변환된 데이터 샘플:', formattedData.slice(0, 3));
            
            // 날짜 순으로 정렬
            formattedData.sort((a, b) => new Date(a.date) - new Date(b.date));
            
            if (selectedCommodity.value === 'gold') {
              goldData.value = formattedData;
            } else {
              silverData.value = formattedData;
            }
            
            console.log(`${selectedCommodity.value} 데이터 로드 완료: ${formattedData.length}개 항목`);
          } else {
            console.error('유효하지 않은 API 응답:', response.data);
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
      
              // 차트 업데이트 (즉시 실행으로 성능 개선)
      filterAndUpdateChart();
      
      // 로딩 완료 (차트 업데이트 후)
      loading.value = false;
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
      
      // 실시간 가격 업데이트
      await fetchRealtimePrice();
    };

    const onDateChange = () => {
      console.log('날짜 필터 변경됨');
      
      // 차트를 즉시 업데이트 (UI 반응 속도 향상)
      filterAndUpdateChart();
      
      // 가격 변동 계산은 병렬로 실행 (블로킹 없이)
      fetchPriceChange();
    };

    // 라이프사이클 훅
    onMounted(async () => {
      console.log('CommodityCompareView 마운트됨');
      
      try {
        // DOM이 완전히 렌더링될 때까지 대기
        await nextTick();
        
        console.log('캔버스 ref 상태:', chartCanvas.value);
        
        if (!chartCanvas.value) {
          console.error('캔버스 요소를 찾을 수 없습니다');
          return;
        }
        
        console.log('캔버스 요소 확인됨');
        
        // 초기 데이터 로드
        await fetchCommodityData();
        
        // 실시간 가격 조회
        await fetchRealtimePrice();
        
        // 자동 업데이트 시작
        if (autoRefreshEnabled.value) {
          startAutoRefresh();
        }
        
        console.log('초기화 완료');
        
      } catch (error) {
        console.error('컴포넌트 초기화 중 오류:', error);
      }
    });

    onUnmounted(() => {
      console.log('CommodityCompareView 언마운트됨');
      safelyDestroyChart();
      stopAutoRefresh();
    });

    return {
      // 기존 상태
      loading,
      selectedCommodity,
      startDate,
      endDate,
      chartCanvas,
      goldData,
      silverData,
      filteredData,
      currentPriceInfo,
      apiError,
      chartReady,
      chartKey,
      
      // 실시간 가격 상태
      realtimePrice,
      realtimeLoading,
      realtimeError,
      lastUpdated,
      priceChangeData,
      autoRefreshEnabled,
      
      // 계산된 속성
      commodityLabel,
      formatDateRange,
      isPriceUp,
      priceChange,
      priceChangePercent,
      
      // 메소드
      formatDate,
      resetFilters,
      fetchRealtimePrice,
      fetchPriceChange,
      toggleAutoRefresh,
      onCommodityChange,
      onDateChange
    };
  }
}
</script>

<style scoped>
.commodity-compare {
  padding: 60px;
  margin: 0 auto;
  max-width: 1400px;
  position: relative;
  z-index: 1;
  background: #f8f9fa;
  border-radius: 15px;
  box-shadow: 0 5px 20px rgba(0, 0, 0, 0.1);
}

.main-container {
  max-width: 1200px;
  margin: 0 auto;
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  padding: 25px;
}

.title {
  text-align: center;
  color: #333;
  margin-bottom: 25px;
  font-size: 1.6rem;
  font-weight: 600;
}

.content-container {
  display: grid;
  grid-template-columns: 300px 1fr;
  gap: 25px;
  min-height: 500px;
  align-items: start;
}

/* 사이드바 스타일 */
.sidebar {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.filter-box, .realtime-price-box {
  background: #f8f9fa;
  border-radius: 8px;
  padding: 20px;
  border: 1px solid #e9ecef;
}

.realtime-price-box {
  min-height: 350px;
  max-height: 350px;
  overflow-y: auto;
}

.filter-box h3, .realtime-price-box h4 {
  margin: 0 0 20px 0;
  color: #333;
  font-size: 1.1rem;
  font-weight: 600;
}

.filter-item {
  margin-bottom: 15px;
}

.filter-item label {
  display: block;
  margin-bottom: 6px;
  font-weight: 500;
  color: #495057;
  font-size: 14px;
}

.filter-item select,
.filter-item input {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid #ced4da;
  border-radius: 4px;
  font-size: 14px;
  background: white;
}

.reset-btn {
  width: 100%;
  background: #6c757d;
  color: white;
  border: none;
  padding: 10px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  transition: background-color 0.3s;
}

.reset-btn:hover {
  background: #5a6268;
}

/* 실시간 가격 정보 스타일 */
.current-price-section {
  text-align: left;
  margin-bottom: 15px;
  padding: 15px;
  background: white;
  border-radius: 8px;
  border-left: 4px solid #007bff;
}

.price-label {
  font-weight: 500;
  color: #495057;
  font-size: 14px;
  margin-bottom: 5px;
}

.price-value {
  font-size: 1.6rem;
  font-weight: bold;
  color: #007bff;
  margin-bottom: 3px;
}

.price-unit {
  font-size: 13px;
  color: #6c757d;
  font-weight: 500;
}

.last-update-section {
  text-align: center;
  font-size: 12px;
  color: #6c757d;
  margin-bottom: 15px;
  padding: 8px;
  background: #e9ecef;
  border-radius: 4px;
}

.price-change-info {
  border-top: 1px solid #dee2e6;
  padding-top: 15px;
  margin-top: 15px;
}

.price-change-info h5 {
  margin: 0 0 15px 0;
  color: #2c3e50;
  font-size: 1rem;
  font-weight: 600;
}

.change-details {
  background: #ffffff;
  border: 1px solid #e9ecef;
  border-radius: 6px;
  padding: 12px;
}

.change-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
  font-size: 14px;
}

.change-row:last-child {
  margin-bottom: 0;
}

.change-label {
  color: #495057;
  font-weight: 500;
}

.change-value {
  font-weight: 600;
  color: #333;
}

.price-up {
  color: #dc3545 !important;
  font-weight: 700 !important;
}

.price-down {
  color: #28a745 !important;
  font-weight: 700 !important;
}

.retry-btn-small {
  background: #6c757d;
  color: white;
  border: none;
  padding: 6px 12px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
  margin-top: 8px;
  transition: background-color 0.3s;
}

.retry-btn-small:hover {
  background: #5a6268;
}

.error-detail {
  font-size: 11px;
  color: #6c757d;
  margin-top: 5px;
}

.loading-small {
  text-align: center;
  padding: 15px;
  color: #6c757d;
  font-size: 13px;
}

.error-message-small {
  text-align: center;
  color: #dc3545;
  font-size: 13px;
}

/* 메인 콘텐츠 스타일 */
.main-content {
  background: #f8f9fa;
  border-radius: 8px;
  padding: 20px;
  border: 1px solid #e9ecef;
  height: fit-content;
}

.auto-update-control {
  text-align: right;
  margin-bottom: 20px;
}

.auto-update-btn {
  background: #6c757d;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  transition: background-color 0.3s;
}

.auto-update-btn:hover {
  background: #5a6268;
}

.loading {
  text-align: center;
  padding: 40px;
  color: #666;
  font-size: 1.1rem;
}

.error-message {
  text-align: center;
  padding: 40px;
  color: #dc3545;
}

.error-detail {
  font-size: 0.9rem;
  margin-top: 10px;
  color: #666;
}

.chart-container {
  position: relative;
  height: 500px;
  max-height: 500px;
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 10px;
  border-bottom: 1px solid #e9ecef;
}

.chart-header h3 {
  margin: 0;
  color: #333;
  font-size: 1.2rem;
  font-weight: 600;
}

.chart-period {
  color: #6c757d;
  font-size: 14px;
  background: #fff;
  padding: 4px 12px;
  border-radius: 12px;
  border: 1px solid #e9ecef;
}

.chart-wrapper {
  position: relative;
  height: 420px;
  max-height: 420px;
  width: 100%;
  overflow: hidden;
}

/* 차트 오버레이 스타일 */
.chart-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.9);
  z-index: 10;
}

.loading-overlay {
  background: rgba(248, 249, 250, 0.95);
}

.error-overlay {
  background: rgba(255, 255, 255, 0.95);
}

.no-data-overlay {
  background: rgba(255, 255, 255, 0.9);
  flex-direction: column;
  text-align: center;
  color: #666;
}

.reset-filters-btn {
  background: #007bff;
  color: white;
  border: none;
  padding: 10px 20px;
  border-radius: 6px;
  cursor: pointer;
  margin-top: 10px;
  transition: background-color 0.3s;
}

.reset-filters-btn:hover {
  background: #0056b3;
}

/* 반응형 디자인 */
@media (max-width: 768px) {
  .commodity-compare {
    padding: 10px;
  }
  
  .main-container {
    padding: 20px;
  }
  
  .content-container {
    grid-template-columns: 1fr;
    gap: 15px;
  }
  
  .sidebar {
    order: 2;
  }
  
  .main-content {
    order: 1;
  }
  
  .chart-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
  
  .chart-wrapper {
    height: 300px;
    max-height: 300px;
  }
  
  .realtime-price-box {
    min-height: auto;
    max-height: none;
  }
}
</style> 