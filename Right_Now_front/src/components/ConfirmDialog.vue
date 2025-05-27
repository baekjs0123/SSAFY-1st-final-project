<template>
  <Teleport to="body">
    <Transition name="modal">
      <div v-if="isVisible" class="modal-overlay" @click="handleOverlayClick">
        <div class="modal-dialog" @click.stop>
          <div class="modal-content">
            <div class="modal-header">
              <div class="modal-icon">
                <i class="fas fa-question-circle"></i>
              </div>
              <h3 class="modal-title">확인</h3>
            </div>
            <div class="modal-body">
              <p class="modal-message">{{ message }}</p>
            </div>
            <div class="modal-footer">
              <button 
                type="button" 
                class="btn btn-cancel" 
                @click="handleCancel"
                ref="cancelBtn"
              >
                취소
              </button>
              <button 
                type="button" 
                class="btn btn-confirm" 
                @click="handleConfirm"
                ref="confirmBtn"
              >
                확인
              </button>
            </div>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script>
import { ref, nextTick } from 'vue'

export default {
  name: 'ConfirmDialog',
  setup() {
    const isVisible = ref(false)
    const message = ref('')
    let resolvePromise = null
    const cancelBtn = ref(null)
    const confirmBtn = ref(null)

    const show = (msg) => {
      message.value = msg
      isVisible.value = true
      
      nextTick(() => {
        confirmBtn.value?.focus()
      })

      return new Promise((resolve) => {
        resolvePromise = resolve
      })
    }

    const hide = () => {
      isVisible.value = false
      resolvePromise = null
    }

    const handleConfirm = () => {
      hide()
      if (resolvePromise) {
        resolvePromise(true)
      }
    }

    const handleCancel = () => {
      hide()
      if (resolvePromise) {
        resolvePromise(false)
      }
    }

    const handleOverlayClick = () => {
      handleCancel()
    }

    const handleKeydown = (event) => {
      if (!isVisible.value) return
      
      if (event.key === 'Escape') {
        handleCancel()
      } else if (event.key === 'Enter') {
        handleConfirm()
      }
    }

    // 키보드 이벤트 리스너 등록
    document.addEventListener('keydown', handleKeydown)

    return {
      isVisible,
      message,
      show,
      hide,
      handleConfirm,
      handleCancel,
      handleOverlayClick,
      cancelBtn,
      confirmBtn
    }
  }
}

// 전역 확인 다이얼로그 인스턴스
let confirmDialogInstance = null

export const showConfirm = (message) => {
  if (!confirmDialogInstance) {
    console.warn('ConfirmDialog가 마운트되지 않았습니다.')
    return Promise.resolve(false)
  }
  return confirmDialogInstance.show(message)
}

export const setConfirmDialogInstance = (instance) => {
  confirmDialogInstance = instance
}
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  backdrop-filter: blur(4px);
  z-index: 9999;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.modal-dialog {
  width: 100%;
  max-width: 400px;
  background: white;
  border-radius: 16px;
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
  overflow: hidden;
  transform: translateY(0);
}

.modal-content {
  padding: 0;
}

.modal-header {
  padding: 24px 24px 16px;
  text-align: center;
}

.modal-icon {
  width: 48px;
  height: 48px;
  background: #FEF3C7;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 16px;
}

.modal-icon i {
  font-size: 24px;
  color: #F59E0B;
}

.modal-title {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: #1F2937;
}

.modal-body {
  padding: 0 24px 24px;
  text-align: center;
}

.modal-message {
  margin: 0;
  color: #6B7280;
  line-height: 1.5;
  white-space: pre-wrap;
  word-break: break-word;
}

.modal-footer {
  padding: 16px 24px 24px;
  display: flex;
  gap: 12px;
  justify-content: center;
}

.btn {
  border: none;
  border-radius: 8px;
  padding: 10px 20px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
  min-width: 80px;
}

.btn:focus {
  outline: none;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.btn-cancel {
  background: #F3F4F6;
  color: #374151;
  border: 1px solid #D1D5DB;
}

.btn-cancel:hover {
  background: #E5E7EB;
  border-color: #9CA3AF;
}

.btn-confirm {
  background: #3B82F6;
  color: white;
  border: 1px solid #3B82F6;
}

.btn-confirm:hover {
  background: #2563EB;
  border-color: #2563EB;
}

.btn-confirm:active {
  background: #1D4ED8;
  border-color: #1D4ED8;
}

/* 모달 애니메이션 */
.modal-enter-active {
  transition: all 0.3s ease;
}

.modal-leave-active {
  transition: all 0.2s ease;
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}

.modal-enter-from .modal-dialog {
  transform: translateY(-20px) scale(0.95);
}

.modal-leave-to .modal-dialog {
  transform: translateY(-20px) scale(0.95);
}

/* 반응형 디자인 */
@media (max-width: 480px) {
  .modal-dialog {
    max-width: 90vw;
    margin: 0 auto;
  }
  
  .modal-footer {
    flex-direction: column;
  }
  
  .btn {
    width: 100%;
  }
}
</style> 