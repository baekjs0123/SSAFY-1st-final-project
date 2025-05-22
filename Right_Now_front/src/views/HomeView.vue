<template>
  <div class="home">
    <h1>Right Now Finance</h1>
    
    <div class="admin-actions" v-if="isAdmin">
      <div class="action-buttons">
        <button @click="saveDepositData" :disabled="isLoading">
          {{ isLoading ? '처리 중...' : '정기예금 데이터 DB 저장' }}
        </button>
        <button @click="saveSavingData" :disabled="isLoading">
          {{ isLoading ? '처리 중...' : '적금 데이터 DB 저장' }}
        </button>
      </div>
      <div v-if="message" class="message" :class="{ success: isSuccess, error: !isSuccess }">
        {{ message }}
      </div>
    </div>
    
    <div class="menu-container">
      <router-link to="/deposit" class="menu-item">정기예금</router-link>
      <router-link to="/saving" class="menu-item">적금</router-link>
    </div>
  </div>
</template>

<script>
import { useFinanceStore } from '@/stores/finance';
import { ref } from 'vue';

export default {
  name: 'HomeView',
  setup() {
    const financeStore = useFinanceStore();
    const isAdmin = ref(true); // 실제로는 사용자 권한에 따라 설정
    const isLoading = ref(false);
    const message = ref('');
    const isSuccess = ref(false);
    
    const showMessage = (msg, success) => {
      message.value = msg;
      isSuccess.value = success;
      setTimeout(() => {
        message.value = '';
      }, 3000);
    };
    
    const saveDepositData = async () => {
      isLoading.value = true;
      try {
        await financeStore.saveDepositProducts();
        showMessage('정기예금 데이터가 성공적으로 DB에 저장되었습니다.', true);
      } catch (error) {
        console.error('정기예금 데이터 저장 중 오류:', error);
        showMessage('정기예금 데이터 저장 중 오류가 발생했습니다.', false);
      } finally {
        isLoading.value = false;
      }
    };
    
    const saveSavingData = async () => {
      isLoading.value = true;
      try {
        await financeStore.saveSavingProducts();
        showMessage('적금 데이터가 성공적으로 DB에 저장되었습니다.', true);
      } catch (error) {
        console.error('적금 데이터 저장 중 오류:', error);
        showMessage('적금 데이터 저장 중 오류가 발생했습니다.', false);
      } finally {
        isLoading.value = false;
      }
    };
    
    return {
      isAdmin,
      isLoading,
      message,
      isSuccess,
      saveDepositData,
      saveSavingData
    };
  }
}
</script>

<style scoped>
.home {
  text-align: center;
  padding: 30px;
}

.admin-actions {
  margin: 20px 0;
  padding: 20px;
  background-color: #f8f9fa;
  border-radius: 8px;
  max-width: 600px;
  margin: 20px auto;
}

.action-buttons {
  display: flex;
  justify-content: center;
  gap: 15px;
}

.action-buttons button {
  background-color: #4CAF50;
  color: white;
  border: none;
  padding: 10px 15px;
  border-radius: 5px;
  cursor: pointer;
  font-weight: bold;
  transition: background-color 0.3s;
}

.action-buttons button:hover {
  background-color: #45a049;
}

.action-buttons button:disabled {
  background-color: #cccccc;
  cursor: not-allowed;
}

.message {
  margin-top: 15px;
  padding: 10px;
  border-radius: 5px;
}

.success {
  background-color: #d4edda;
  color: #155724;
}

.error {
  background-color: #f8d7da;
  color: #721c24;
}

.menu-container {
  display: flex;
  justify-content: center;
  gap: 20px;
  margin-top: 30px;
}

.menu-item {
  background-color: #4CAF50;
  color: white;
  padding: 15px 30px;
  text-decoration: none;
  border-radius: 5px;
  font-weight: bold;
  transition: background-color 0.3s;
}

.menu-item:hover {
  background-color: #45a049;
}
</style> 