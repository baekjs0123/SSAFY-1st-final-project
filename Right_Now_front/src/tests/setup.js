import { config } from '@vue/test-utils'
import { createPinia } from 'pinia'

// 전역 테스트 설정
config.global.plugins = [createPinia()]

// Mock localStorage
Object.defineProperty(window, 'localStorage', {
  value: {
    getItem: vi.fn(),
    setItem: vi.fn(),
    removeItem: vi.fn(),
    clear: vi.fn(),
  },
  writable: true,
})

// Mock sessionStorage
Object.defineProperty(window, 'sessionStorage', {
  value: {
    getItem: vi.fn(),
    setItem: vi.fn(),
    removeItem: vi.fn(),
    clear: vi.fn(),
  },
  writable: true,
})

// Mock console.error to avoid noise in tests
global.console = {
  ...console,
  error: vi.fn(),
} 