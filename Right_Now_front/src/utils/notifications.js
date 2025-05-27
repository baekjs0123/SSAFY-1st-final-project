import { showSuccess, showError, showWarning, showInfo } from '@/components/NotificationSystem.vue'
import { showConfirm } from '@/components/ConfirmDialog.vue'

// 기존 alert를 대체할 함수들
export const customAlert = (message, type = 'info') => {
  switch (type) {
    case 'success':
      return showSuccess(message)
    case 'error':
      return showError(message)
    case 'warning':
      return showWarning(message)
    default:
      return showInfo(message)
  }
}

// 기존 confirm을 대체할 함수
export const customConfirm = (message) => {
  return showConfirm(message)
}

// 성공 메시지
export const showSuccessMessage = (message) => {
  return showSuccess(message)
}

// 에러 메시지
export const showErrorMessage = (message) => {
  return showError(message)
}

// 경고 메시지
export const showWarningMessage = (message) => {
  return showWarning(message)
}

// 정보 메시지
export const showInfoMessage = (message) => {
  return showInfo(message)
}

// 직접 export (기존 코드와의 호환성을 위해)
export { showSuccess, showError, showWarning, showInfo }

// 기존 alert(), confirm() 함수를 오버라이드
if (typeof window !== 'undefined') {
  // 원본 함수들을 백업
  window._originalAlert = window.alert
  window._originalConfirm = window.confirm
  
  // 새로운 함수들로 오버라이드
  window.alert = (message) => {
    if (typeof message === 'string') {
      return customAlert(message, 'info')
    }
    // 기본 alert 동작 유지 (개발 환경에서 디버깅용)
    return window._originalAlert(message)
  }
  
  window.confirm = (message) => {
    if (typeof message === 'string') {
      return customConfirm(message)
    }
    // 기본 confirm 동작 유지
    return window._originalConfirm(message)
  }
}

// Vue 앱에서 사용할 수 있는 글로벌 프로퍼티
export const installNotifications = (app) => {
  app.config.globalProperties.$alert = customAlert
  app.config.globalProperties.$confirm = customConfirm
  app.config.globalProperties.$showSuccess = showSuccessMessage
  app.config.globalProperties.$showError = showErrorMessage
  app.config.globalProperties.$showWarning = showWarningMessage
  app.config.globalProperties.$showInfo = showInfoMessage
} 