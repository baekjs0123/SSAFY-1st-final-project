import { describe, it, expect, beforeEach, vi } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import StockSearch from '@/components/StockSearch.vue'
import { useStockStore } from '@/stores/stockStore.js'

describe('StockSearch Component', () => {
  let wrapper
  let stockStore

  beforeEach(() => {
    setActivePinia(createPinia())
    stockStore = useStockStore()
    
    // Mock store methods
    stockStore.searchStocks = vi.fn()
    stockStore.searchResults = []
    stockStore.loading = false
    stockStore.error = null

    wrapper = mount(StockSearch, {
      global: {
        plugins: [createPinia()]
      }
    })
  })

  afterEach(() => {
    wrapper.unmount()
  })

  it('컴포넌트가 정상적으로 렌더링된다', () => {
    expect(wrapper.exists()).toBe(true)
    expect(wrapper.find('input[type="text"]').exists()).toBe(true)
    expect(wrapper.find('button').exists()).toBe(true)
  })

  it('검색어 입력이 정상적으로 동작한다', async () => {
    const input = wrapper.find('input[type="text"]')
    await input.setValue('삼성전자')
    
    expect(wrapper.vm.query).toBe('삼성전자')
  })

  it('검색 버튼 클릭시 searchStocks가 호출된다', async () => {
    const input = wrapper.find('input[type="text"]')
    await input.setValue('삼성전자')
    
    const button = wrapper.find('button')
    await button.trigger('click')
    
    expect(stockStore.searchStocks).toHaveBeenCalledWith('삼성전자')
  })

  it('Enter 키 입력시 검색이 실행된다', async () => {
    const input = wrapper.find('input[type="text"]')
    await input.setValue('삼성전자')
    await input.trigger('keyup.enter')
    
    expect(stockStore.searchStocks).toHaveBeenCalledWith('삼성전자')
  })

  it('빈 검색어로는 검색할 수 없다', async () => {
    const button = wrapper.find('button')
    await button.trigger('click')
    
    expect(stockStore.searchStocks).not.toHaveBeenCalled()
  })

  it('검색 결과가 정상적으로 표시된다', async () => {
    stockStore.searchResults = [
      {
        symbol: '005930.KS',
        description: '삼성전자',
        exchange: 'KRX'
      },
      {
        symbol: '000660.KS', 
        description: 'SK하이닉스',
        exchange: 'KRX'
      }
    ]

    await wrapper.vm.$nextTick()
    
    const results = wrapper.findAll('.search-result-item')
    expect(results).toHaveLength(2)
    expect(results[0].text()).toContain('005930.KS')
    expect(results[0].text()).toContain('삼성전자')
  })

  it('주식 선택시 이벤트가 발생한다', async () => {
    stockStore.searchResults = [
      {
        symbol: '005930.KS',
        description: '삼성전자',
        exchange: 'KRX'
      }
    ]

    await wrapper.vm.$nextTick()
    
    const resultItem = wrapper.find('.search-result-item')
    await resultItem.trigger('click')
    
    expect(wrapper.emitted()).toHaveProperty('stock-selected')
    expect(wrapper.emitted('stock-selected')[0]).toEqual([{
      symbol: '005930.KS',
      description: '삼성전자',
      exchange: 'KRX'
    }])
  })

  it('로딩 상태가 표시된다', async () => {
    stockStore.loading = true
    await wrapper.vm.$nextTick()
    
    expect(wrapper.find('.loading-spinner').exists()).toBe(true)
    expect(wrapper.find('button').attributes('disabled')).toBeDefined()
  })

  it('에러 상태가 표시된다', async () => {
    stockStore.error = '검색 중 오류가 발생했습니다'
    await wrapper.vm.$nextTick()
    
    expect(wrapper.find('.error-message').exists()).toBe(true)
    expect(wrapper.find('.error-message').text()).toContain('검색 중 오류가 발생했습니다')
  })

  it('검색 결과가 없을 때 메시지가 표시된다', async () => {
    stockStore.searchResults = []
    wrapper.vm.hasSearched = true
    await wrapper.vm.$nextTick()
    
    expect(wrapper.find('.no-results').exists()).toBe(true)
    expect(wrapper.find('.no-results').text()).toContain('검색 결과가 없습니다')
  })
}) 