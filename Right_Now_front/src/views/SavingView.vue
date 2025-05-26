<template>
  <div class="saving">
    <h2 class="title">적금</h2>

    <div class="content-container">
      <!-- 필터링 사이드바 -->
      <div class="sidebar" v-if="!financeStore.loading">
        <div class="filter-box">
          <h3>검색 조건</h3>
          
          <div class="filter-item">
            <label for="bank">은행 선택하기</label>
            <select v-model="financeStore.selectedSavingBank" id="bank" @change="filterProducts">
              <option value="">전체 은행</option>
              <option v-for="bank in financeStore.savingBankList" :key="bank" :value="bank">{{ bank }}</option>
            </select>
          </div>
          
          <div class="filter-item">
            <label for="term">저축 기간</label>
            <select v-model="financeStore.selectedSavingTerm" id="term" @change="filterProducts">
              <option value="">전체 기간</option>
              <option value="under12">12개월 미만</option>
              <option value="12">12개월(1년)</option>
              <option value="24">24개월(2년)</option>
              <option value="36">36개월(3년)</option>
            </select>
          </div>
          
          <div class="filter-item">
            <label for="rsrv-type">적립 유형</label>
            <select v-model="financeStore.selectedSavingRsrvType" id="rsrv-type" @change="filterProducts">
              <option value="">전체 유형</option>
              <option v-for="type in financeStore.savingRsrvTypeList" :key="type" :value="type">{{ type }}</option>
            </select>
          </div>
          
          <div class="filter-item">
            <label for="sort-option">정렬 옵션</label>
            <select v-model="financeStore.savingSortOption" id="sort-option" @change="filterProducts">
              <option value="">기본 정렬</option>
              <option value="intr_rate_asc">기본금리 오름차순</option>
              <option value="intr_rate_desc">기본금리 내림차순</option>
              <option value="intr_rate2_asc">최고우대금리 오름차순</option>
              <option value="intr_rate2_desc">최고우대금리 내림차순</option>
            </select>
          </div>
          
          <div class="filter-item">
            <label for="search">상품명 검색</label>
            <div class="search-input">
              <input 
                type="text" 
                v-model="financeStore.savingSearchKeyword" 
                @input="filterProducts" 
                placeholder="상품명 검색"
                id="search"
              >
              <button @click="filterProducts" class="search-btn">검색</button>
            </div>
          </div>
        </div>
      </div>

      <!-- 메인 콘텐츠 영역 -->
      <div class="main-content">
        <!-- 로딩 표시 -->
        <div v-if="financeStore.loading" class="loading">
          데이터를 불러오는 중입니다...
        </div>

        <!-- 상품 목록 테이블 -->
        <div v-if="!financeStore.loading" class="products-table-container">
          <div class="result-count">
            총 {{ financeStore.filteredGroupedSavingProducts.length }}개의 상품이 검색되었습니다.
          </div>
          <table class="products-table">
            <thead>
              <tr>
                <th>은행명</th>
                <th>상품명</th>
                <th>적립 유형</th>
                <th>금리 유형</th>
                <th class="term-header">6개월<br/>(Click to sort<br/>ascending)</th>
                <th class="term-header">12개월<br/>(Click to sort<br/>ascending)</th>
                <th class="term-header">24개월<br/>(Click to sort<br/>ascending)</th>
                <th class="term-header">36개월<br/>(Click to sort<br/>ascending)</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="product in financeStore.filteredGroupedSavingProducts" :key="product.fin_prdt_cd" @click="showProductDetail(product)">
                <td>{{ product.kor_co_nm }}</td>
                <td>{{ product.fin_prdt_nm }}</td>
                <td>{{ getRsrvTypes(product) }}</td>
                <td>{{ getIntrRateType(product) }}</td>
                <td>{{ getInterestRate(product, 6) }}</td>
                <td>{{ getInterestRate(product, 12) }}</td>
                <td>{{ getInterestRate(product, 24) }}</td>
                <td>{{ getInterestRate(product, 36) }}</td>
              </tr>
              <tr v-if="financeStore.filteredGroupedSavingProducts.length === 0">
                <td colspan="9" class="no-data">데이터가 없습니다.</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- 상품 상세정보 모달 -->
    <div v-if="selectedProduct" class="modal">
      <div class="modal-content">
        <span class="close" @click="closeModal">&times;</span>
        <h3>{{ selectedProduct.fin_prdt_nm }}</h3>
        <div class="modal-details">
          <p><strong>은행명:</strong> {{ selectedProduct.kor_co_nm }}</p>
          <p><strong>가입 방법:</strong> {{ selectedProduct.join_way }}</p>
          <p><strong>가입 대상:</strong> {{ selectedProduct.join_member }}</p>
          <p><strong>적립 유형:</strong> {{ getRsrvTypes(selectedProduct) }}</p>
          
          <div class="interest-rates-table">
            <h4>금리 정보</h4>
            <table>
              <thead>
                <tr>
                  <th>저축 기간</th>
                  <th>적립 유형</th>
                  <th>금리 유형</th>
                  <th>기본 금리</th>
                  <th>최고 우대금리</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="option in selectedProduct.options" :key="`${option.fin_prdt_cd}-${option.save_trm}-${option.rsrv_type_nm}`">
                  <td>{{ option.save_trm }}개월</td>
                  <td>{{ option.rsrv_type_nm || '-' }}</td>
                  <td>{{ option.intr_rate_type_nm }}</td>
                  <td>{{ option.intr_rate >= 0 ? option.intr_rate + '%' : '-' }}</td>
                  <td class="highlight">{{ option.intr_rate2 >= 0 ? option.intr_rate2 + '%' : '-' }}</td>
                </tr>
              </tbody>
            </table>
          </div>
          
          <div class="special-condition">
            <h4>우대조건</h4>
            <p>{{ selectedProduct.spcl_cnd || '우대조건 없음' }}</p>
          </div>
          
          <div class="maturity-interest">
            <h4>만기 후 이자율</h4>
            <p>{{ selectedProduct.mtrt_int || '만기 후 이자율 정보 없음' }}</p>
          </div>
          
          <div class="etc-note">
            <h4>기타 유의사항</h4>
            <p>{{ selectedProduct.etc_note || '기타 유의사항 없음' }}</p>
          </div>
          
          <!-- 가입하기 버튼 섹션 -->
          <div v-if="authStore.isAuthenticated" class="subscription-section">
            <div class="subscription-options">
              <h4>가입 기간 선택</h4>
              <div class="term-options">
                <button 
                  v-for="option in selectedProduct.options" 
                  :key="`term-${option.save_trm}-${option.rsrv_type_nm}`"
                  @click="selectTerm(option)"
                  :class="['term-btn', { active: selectedTerm?.save_trm === option.save_trm && selectedTerm?.rsrv_type_nm === option.rsrv_type_nm }]"
                >
                  {{ option.save_trm }}개월
                  <br>
                  <small>{{ option.rsrv_type_nm || '자유적립형' }}</small>
                  <br>
                  <small>{{ option.intr_rate2 >= 0 ? option.intr_rate2 + '%' : (option.intr_rate >= 0 ? option.intr_rate + '%' : '-') }}</small>
                </button>
              </div>
            </div>
            
            <div class="subscription-actions">
              <button 
                v-if="!isSubscribed"
                @click="subscribeProduct"
                :disabled="!selectedTerm || subscribing"
                class="subscribe-btn"
              >
                {{ subscribing ? '가입 중...' : '가입하기' }}
              </button>
              <button 
                v-else
                @click="unsubscribeProduct"
                :disabled="unsubscribing"
                class="unsubscribe-btn"
              >
                {{ unsubscribing ? '취소 중...' : '가입 취소' }}
              </button>
            </div>
          </div>
          
          <div v-else class="login-required">
            <p>상품 가입을 위해서는 로그인이 필요합니다.</p>
            <router-link to="/login" class="login-link">로그인하기</router-link>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { useFinanceStore } from '@/stores/financeStore';
import { useAuthStore } from '@/stores/authStore';
import axios from 'axios';

export default {
  name: 'SavingView',
  data() {
    return {
      selectedProduct: null,
      selectedTerm: null,
      isSubscribed: false,
      subscribing: false,
      unsubscribing: false
    }
  },
  created() {
    this.loadData();
  },
  async mounted() {
    // URL 파라미터로 상품 코드가 전달된 경우 해당 상품의 상세 정보를 표시
    const productCode = this.$route.params.productCode;
    if (productCode) {
      // 라우터 state에서 상품 데이터 확인
      const productFromState = this.$router.currentRoute.value.state?.product;
      if (productFromState) {
        // state에서 받은 상품 데이터 사용
        await this.showProductDetail(productFromState);
      } else {
        // 기존 방식대로 상품 코드로 조회
        await this.openProductByCode(productCode);
      }
    }
  },
  computed: {
    financeStore() {
      return useFinanceStore();
    },
    authStore() {
      return useAuthStore();
    }
  },
  methods: {
    async loadData() {
      try {
        // 모든 적금 상품 및 옵션 가져오기
        await this.financeStore.fetchAllSavingOptions();
      } catch (error) {
        console.error('데이터 로드 중 오류:', error);
      }
    },
    
    async openProductByCode(productCode) {
      try {
        // 데이터가 로드될 때까지 기다림
        let attempts = 0;
        const maxAttempts = 50; // 최대 5초 대기
        
        while ((!this.financeStore.filteredGroupedSavingProducts || this.financeStore.filteredGroupedSavingProducts.length === 0) && attempts < maxAttempts) {
          await new Promise(resolve => setTimeout(resolve, 100));
          attempts++;
        }
        
        // 상품 코드로 해당 상품 찾기
        const product = this.financeStore.filteredGroupedSavingProducts.find(
          p => p.fin_prdt_cd === productCode
        );
        
        if (product) {
          await this.showProductDetail(product);
        } else {
          console.warn(`상품 코드 ${productCode}에 해당하는 상품을 찾을 수 없습니다.`);
        }
      } catch (error) {
        console.error('상품 상세 정보 로드 중 오류:', error);
      }
    },
    
    filterProducts() {
      this.financeStore.filterSavingProducts();
    },
    
    // 특정 개월 수의 금리 반환
    getInterestRate(product, term) {
      if (!product.options) return '-';
      
      // 해당 기간의 옵션 찾기
      const options = product.options.filter(opt => parseInt(opt.save_trm) === term);
      if (options.length === 0) return '-';
      
      // 해당 기간 옵션 중 최고 우대금리가 가장 높은 값 선택
      const maxOption = options.reduce((max, option) => {
        const rate2 = option.intr_rate2 >= 0 ? option.intr_rate2 : (option.intr_rate >= 0 ? option.intr_rate : -Infinity);
        const maxRate2 = max.intr_rate2 >= 0 ? max.intr_rate2 : (max.intr_rate >= 0 ? max.intr_rate : -Infinity);
        return rate2 > maxRate2 ? option : max;
      }, options[0]);
      
      return maxOption.intr_rate2 >= 0 ? maxOption.intr_rate2 : (maxOption.intr_rate >= 0 ? maxOption.intr_rate : '-');
    },
    
    // 금리 유형 반환 (첫 번째 옵션의 금리 유형 사용)
    getIntrRateType(product) {
      if (!product.options || product.options.length === 0) return '-';
      return product.options[0].intr_rate_type_nm || '-';
    },
    
    // 적립 유형 문자열로 반환
    getRsrvTypes(product) {
      if (!product.rsrv_types || product.rsrv_types.length === 0) return '-';
      return product.rsrv_types.join(', ');
    },
    
    async showProductDetail(product) {
      this.selectedProduct = product;
      this.selectedTerm = null;
      this.isSubscribed = false;
      
      // 로그인한 사용자인 경우 가입 상태 확인
      if (this.authStore.isAuthenticated) {
        await this.checkSubscriptionStatus();
      }
    },
    
    closeModal() {
      this.selectedProduct = null;
      this.selectedTerm = null;
      this.isSubscribed = false;
    },
    
    selectTerm(option) {
      this.selectedTerm = option;
    },
    
    async checkSubscriptionStatus() {
      if (!this.selectedProduct) return;
      
      try {
        const response = await axios.get(
          `http://localhost:8000/finance/check-subscription/saving/${this.selectedProduct.fin_prdt_cd}/`,
          {
            headers: {
              'Authorization': `Bearer ${this.authStore.accessToken}`
            }
          }
        );
        this.isSubscribed = response.data.is_subscribed;
      } catch (error) {
        console.error('가입 상태 확인 중 오류:', error);
      }
    },
    
    async subscribeProduct() {
      if (!this.selectedProduct || !this.selectedTerm) return;
      
      this.subscribing = true;
      try {
        const response = await axios.post(
          'http://localhost:8000/finance/subscribe/',
          {
            product_type: 'saving',
            product_code: this.selectedProduct.fin_prdt_cd,
            save_term: this.selectedTerm.save_trm
          },
          {
            headers: {
              'Authorization': `Bearer ${this.authStore.accessToken}`,
              'Content-Type': 'application/json'
            }
          }
        );
        
        alert(response.data.message);
        this.isSubscribed = true;
        this.selectedTerm = null;
      } catch (error) {
        alert(error.response?.data?.error || '가입 중 오류가 발생했습니다.');
      } finally {
        this.subscribing = false;
      }
    },
    
    async unsubscribeProduct() {
      if (!this.selectedProduct) return;
      
      if (!confirm('정말로 가입을 취소하시겠습니까?')) return;
      
      this.unsubscribing = true;
      try {
        const response = await axios.delete(
          'http://localhost:8000/finance/unsubscribe/',
          {
            data: {
              product_type: 'saving',
              product_code: this.selectedProduct.fin_prdt_cd
            },
            headers: {
              'Authorization': `Bearer ${this.authStore.accessToken}`,
              'Content-Type': 'application/json'
            }
          }
        );
        
        alert(response.data.message);
        this.isSubscribed = false;
      } catch (error) {
        alert(error.response?.data?.error || '가입 취소 중 오류가 발생했습니다.');
      } finally {
        this.unsubscribing = false;
      }
    }
  }
}
</script>

<style scoped>
.saving {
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

.filter-box {
  background-color: white;
  border-radius: 10px;
  padding: 20px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
  border: 1px solid rgba(99, 102, 241, 0.2);
}

.filter-box h3 {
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
.filter-item input {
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
.filter-item input:focus {
  border-color: var(--primary);
  outline: none;
  box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.2);
}

.search-input {
  display: flex;
  gap: 5px;
  flex-wrap: nowrap;
  width: 100%;
  align-items: center;
}

.search-input input {
  flex-grow: 1;
  min-width: 0;
}

.search-btn {
  background: linear-gradient(to right, var(--primary), var(--accent));
  color: white;
  border: none;
  border-radius: 5px;
  padding: 10px 15px;
  cursor: pointer;
  font-weight: bold;
  transition: all 0.3s ease;
  white-space: nowrap;
}

.search-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2);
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
}

.result-count {
  margin-bottom: 15px;
  font-size: 14px;
  color: #666;
}

.products-table-container {
  overflow-x: auto;
  border-radius: 10px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
  background-color: white;
  border: 1px solid rgba(99, 102, 241, 0.1);
}

.products-table {
  width: 100%;
  border-collapse: collapse;
  margin: 0;
}

.products-table th, .products-table td {
  border: 1px solid #eee;
  padding: 12px;
  text-align: center;
  color: #333;
}

.products-table th {
  background: linear-gradient(to right, rgba(99, 102, 241, 0.9), rgba(6, 182, 212, 0.9));
  color: white;
  font-weight: 600;
  position: sticky;
  top: 0;
  z-index: 1;
  border: none;
}

.term-header {
  font-size: 13px;
  min-width: 90px;
}

.products-table tr:hover {
  background-color: #f5f6ff;
  cursor: pointer;
}

.products-table tr:nth-child(even) {
  background-color: #fafbff;
}

.highlight {
  color: #e91e63;
  font-weight: bold;
}

.no-data {
  text-align: center;
  padding: 30px;
  font-style: italic;
  color: #666;
}

/* 모달 스타일 */
.modal {
  position: fixed;
  z-index: 100;
  left: 0;
  top: 0;
  width: 100%;
  height: 100%;
  overflow: auto;
  background-color: rgba(0, 0, 0, 0.5);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
}

.modal-content {
  background-color: white;
  color: #333;
  margin: auto;
  padding: 25px;
  border-radius: 12px;
  width: 80%;
  max-width: 700px;
  max-height: 80vh;
  overflow-y: auto;
  box-shadow: 0 0 30px rgba(0, 0, 0, 0.1);
  border: 1px solid rgba(99, 102, 241, 0.2);
  position: relative;
}

.close {
  color: #666;
  float: right;
  font-size: 28px;
  font-weight: bold;
  cursor: pointer;
  transition: all 0.3s ease;
}

.close:hover,
.close:focus {
  color: var(--primary);
  text-decoration: none;
}

.modal-content h3 {
  font-size: 24px;
  margin-bottom: 20px;
  padding-bottom: 10px;
  border-bottom: 1px solid rgba(99, 102, 241, 0.3);
  background: linear-gradient(to right, var(--primary), var(--secondary));
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

.modal-details {
  margin-top: 20px;
}

.modal-details p {
  margin-bottom: 10px;
  line-height: 1.6;
  color: #444;
}

.modal-details strong {
  color: var(--primary-dark);
  font-weight: 600;
}

.interest-rates-table {
  margin-top: 30px;
}

.interest-rates-table h4 {
  font-size: 18px;
  margin-bottom: 15px;
  color: #333;
}

.interest-rates-table table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 10px;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.interest-rates-table th,
.interest-rates-table td {
  border: 1px solid #eee;
  padding: 10px;
  text-align: center;
  color: #333;
}

.interest-rates-table th {
  background: linear-gradient(to right, rgba(99, 102, 241, 0.9), rgba(6, 182, 212, 0.9));
  color: white;
  font-weight: 600;
}

.interest-rates-table tr:hover {
  background-color: #f5f6ff;
}

.interest-rates-table tr:nth-child(even) {
  background-color: #fafbff;
}

.special-condition, .maturity-interest, .etc-note {
  margin-top: 25px;
  padding: 15px;
  background-color: #f9f9ff;
  border-radius: 8px;
  border: 1px solid rgba(99, 102, 241, 0.2);
}

.special-condition h4, .maturity-interest h4, .etc-note h4 {
  color: #333;
  margin-bottom: 10px;
  font-size: 18px;
}

.subscription-section {
  margin-top: 25px;
  padding: 15px;
  background-color: #f9f9ff;
  border-radius: 8px;
  border: 1px solid rgba(99, 102, 241, 0.2);
}

.subscription-options {
  margin-bottom: 15px;
}

.subscription-options h4 {
  color: #333;
  margin-bottom: 10px;
  font-size: 18px;
}

.term-options {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.term-btn {
  background: white;
  border: 2px solid #e2e8f0;
  padding: 8px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 12px;
  color: #666;
  width: 80px;
  height: 80px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  line-height: 1.2;
}

.term-btn:hover {
  border-color: var(--primary);
  background-color: rgba(99, 102, 241, 0.05);
}

.term-btn.active {
  border-color: var(--primary);
  background-color: var(--primary);
  color: white;
  font-weight: bold;
}

.subscription-actions {
  margin-top: 15px;
  display: flex;
  gap: 10px;
}

.subscribe-btn, .unsubscribe-btn {
  background: linear-gradient(to right, var(--primary), var(--accent));
  color: white;
  border: none;
  border-radius: 5px;
  padding: 12px 20px;
  cursor: pointer;
  font-weight: bold;
  transition: all 0.3s ease;
  white-space: nowrap;
}

.unsubscribe-btn {
  background: linear-gradient(to right, #e53e3e, #c53030);
}

.subscribe-btn:hover, .unsubscribe-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2);
}

.subscribe-btn:disabled, .unsubscribe-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}

.login-required {
  margin-top: 25px;
  padding: 15px;
  background-color: #f9f9ff;
  border-radius: 8px;
  border: 1px solid rgba(99, 102, 241, 0.2);
  text-align: center;
}

.login-link {
  color: var(--primary);
  text-decoration: none;
  font-weight: bold;
}

.login-link:hover {
  text-decoration: underline;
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
  
  .modal-content {
    width: 95%;
    padding: 15px;
  }
  
  .products-table th, 
  .products-table td {
    padding: 8px;
    font-size: 14px;
  }
  
  .term-options {
    justify-content: center;
  }
  
  .term-btn {
    min-width: 80px;
    text-align: center;
  }
}
</style> 