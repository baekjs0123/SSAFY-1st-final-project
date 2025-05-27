<template>
  <Teleport to="body">
    <div class="notification-container">
      <TransitionGroup name="notification" tag="div">
        <div
          v-for="notification in notifications"
          :key="notification.id"
          :class="['notification', `notification-${notification.type}`]"
          @click="removeNotification(notification.id)"
        >
          <div class="notification-content">
            <div class="notification-icon">
              <i v-if="notification.type === 'success'" class="fas fa-check-circle"></i>
              <i v-else-if="notification.type === 'error'" class="fas fa-exclamation-circle"></i>
              <i v-else-if="notification.type === 'warning'" class="fas fa-exclamation-triangle"></i>
              <i v-else class="fas fa-info-circle"></i>
            </div>
            <div class="notification-message">
              {{ notification.message }}
            </div>
            <button 
              class="notification-close"
              @click.stop="removeNotification(notification.id)"
            >
              <i class="fas fa-times"></i>
            </button>
          </div>
        </div>
      </TransitionGroup>
    </div>
  </Teleport>
</template>

<script>
import { reactive } from 'vue'

const notifications = reactive([])
let notificationId = 0

export default {
  name: 'NotificationSystem',
  setup() {
    const addNotification = (message, type = 'info', duration = 3000) => {
      const id = ++notificationId
      const notification = {
        id,
        message,
        type,
        duration
      }
      
      notifications.push(notification)
      
      if (duration > 0) {
        setTimeout(() => {
          removeNotification(id)
        }, duration)
      }
      
      return id
    }

    const removeNotification = (id) => {
      const index = notifications.findIndex(n => n.id === id)
      if (index > -1) {
        notifications.splice(index, 1)
      }
    }

    const clearAll = () => {
      notifications.splice(0, notifications.length)
    }

    return {
      notifications,
      addNotification,
      removeNotification,
      clearAll
    }
  }
}

// 전역 알림 함수들
export const showNotification = (message, type = 'info', duration = 3000) => {
  const id = ++notificationId
  const notification = {
    id,
    message,
    type,
    duration
  }
  
  notifications.push(notification)
  
  if (duration > 0) {
    setTimeout(() => {
      const index = notifications.findIndex(n => n.id === id)
      if (index > -1) {
        notifications.splice(index, 1)
      }
    }, duration)
  }
  
  return id
}

export const showSuccess = (message, duration = 3000) => {
  return showNotification(message, 'success', duration)
}

export const showError = (message, duration = 5000) => {
  return showNotification(message, 'error', duration)
}

export const showWarning = (message, duration = 4000) => {
  return showNotification(message, 'warning', duration)
}

export const showInfo = (message, duration = 3000) => {
  return showNotification(message, 'info', duration)
}
</script>

<style scoped>
.notification-container {
  position: fixed;
  bottom: 20px;
  right: 20px;
  z-index: 10000;
  pointer-events: none;
}

.notification {
  min-width: 300px;
  max-width: 450px;
  margin-bottom: 10px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.15);
  border: 1px solid rgba(255, 255, 255, 0.2);
  backdrop-filter: blur(10px);
  pointer-events: auto;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.175, 0.885, 0.320, 1.275);
  overflow: hidden;
  position: relative;
}

.notification:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.2);
}

.notification-content {
  display: flex;
  align-items: flex-start;
  padding: 16px 20px;
  gap: 12px;
}

.notification-icon {
  flex-shrink: 0;
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  font-size: 14px;
  margin-top: 2px;
}

.notification-message {
  flex: 1;
  font-size: 14px;
  line-height: 1.5;
  color: #374151;
  white-space: pre-wrap;
  word-break: break-word;
}

.notification-close {
  flex-shrink: 0;
  width: 20px;
  height: 20px;
  border: none;
  background: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  color: #9CA3AF;
  transition: all 0.2s ease;
  font-size: 12px;
}

.notification-close:hover {
  background: rgba(0, 0, 0, 0.1);
  color: #374151;
}

/* 성공 알림 */
.notification-success {
  border-left: 4px solid #10B981;
}

.notification-success .notification-icon {
  background: #D1FAE5;
  color: #10B981;
}

/* 에러 알림 */
.notification-error {
  border-left: 4px solid #EF4444;
}

.notification-error .notification-icon {
  background: #FEE2E2;
  color: #EF4444;
}

/* 경고 알림 */
.notification-warning {
  border-left: 4px solid #F59E0B;
}

.notification-warning .notification-icon {
  background: #FEF3C7;
  color: #F59E0B;
}

/* 정보 알림 */
.notification-info {
  border-left: 4px solid #3B82F6;
}

.notification-info .notification-icon {
  background: #DBEAFE;
  color: #3B82F6;
}

/* 애니메이션 */
.notification-enter-active {
  transition: all 0.5s cubic-bezier(0.175, 0.885, 0.320, 1.275);
}

.notification-leave-active {
  transition: all 0.3s cubic-bezier(0.600, -0.280, 0.735, 0.045);
}

.notification-enter-from {
  transform: translateX(100%);
  opacity: 0;
}

.notification-leave-to {
  transform: translateX(100%);
  opacity: 0;
}

.notification-move {
  transition: transform 0.3s ease;
}

/* 반응형 디자인 */
@media (max-width: 480px) {
  .notification-container {
    left: 20px;
    right: 20px;
    bottom: 20px;
  }
  
  .notification {
    min-width: unset;
    max-width: unset;
    width: 100%;
  }
}
</style> 