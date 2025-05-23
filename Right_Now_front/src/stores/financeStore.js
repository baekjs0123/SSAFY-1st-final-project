import { ref, computed, onMounted, watch } from "vue"
import { defineStore } from "pinia"
import axios from "axios"

export const useFinanceStore = defineStore("finance", () => {
  const API_URL = "http://127.0.0.1:8000"

  const savingProducts = ref([])
  const depositProducts = ref([])
  const loading = ref(false)

  const depositOptions = ref([])
  const mergedDepositOptions = ref([])
  const filteredDepositOptions = ref([])
  
  // 상품별로 구성된 예금 데이터
  const groupedDepositProducts = ref([])
  const filteredGroupedDepositProducts = ref([])
  
  const depositBankList = ref([])
  const selectedDepositBank = ref('')
  const selectedDepositTerm = ref('')
  const depositSearchKeyword = ref('')
  const depositSortOption = ref('') // 정렬 옵션 저장 (empty, intr_rate_asc, intr_rate_desc, intr_rate2_asc, intr_rate2_desc)

  const savingOptions = ref([])
  const mergedSavingOptions = ref([])
  const filteredSavingOptions = ref([])
  
  // 상품별로 구성된 적금 데이터
  const groupedSavingProducts = ref([])
  const filteredGroupedSavingProducts = ref([])
  
  const savingBankList = ref([])
  const savingRsrvTypeList = ref([])
  const selectedSavingBank = ref('')
  const selectedSavingTerm = ref('')
  const selectedSavingRsrvType = ref('')
  const savingSearchKeyword = ref('')
  const savingSortOption = ref('') // 정렬 옵션 저장 (empty, intr_rate_asc, intr_rate_desc, intr_rate2_asc, intr_rate2_desc)

  const fetchSavingProducts = async () => {
    loading.value = true
    try {
      const response = await axios.get(`${API_URL}/finance/saving-products/`)
      savingProducts.value = response.data
      
      savingBankList.value = [...new Set(savingProducts.value.map(product => product.kor_co_nm))].sort()
      
      return savingProducts.value
    } catch (error) {
      console.error('적금 상품 목록 조회 실패:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  const fetchDepositProducts = async () => {
    loading.value = true
    try {
      const response = await axios.get(`${API_URL}/finance/deposit-products/`)
      depositProducts.value = response.data
      
      depositBankList.value = [...new Set(depositProducts.value.map(product => product.kor_co_nm))].sort()
      
      return depositProducts.value
    } catch (error) {
      console.error('정기예금 상품 목록 조회 실패:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  const fetchSavingProductOptions = async (finPrdtCd) => {
    try {
      const response = await axios.get(`${API_URL}/finance/saving-product-options/${finPrdtCd}/`)
      return response.data
    } catch (error) {
      console.error(`${finPrdtCd} 상품의 옵션 조회 실패:`, error)
      return []
    }
  }

  const fetchAllSavingOptions = async () => {
    loading.value = true
    try {
      if (savingProducts.value.length === 0) {
        await fetchSavingProducts()
      }
      
      const options = []
      const promises = savingProducts.value.map(product => 
        fetchSavingProductOptions(product.fin_prdt_cd)
          .then(optionsData => {
            const productOptions = optionsData.map(option => ({
              ...option,
              product: product
            }))
            options.push(...productOptions)
          })
      )
      
      await Promise.allSettled(promises)
      
      mergedSavingOptions.value = options
      filteredSavingOptions.value = options
      
      savingRsrvTypeList.value = [...new Set(options.map(option => option.rsrv_type_nm).filter(Boolean))].sort()
      
      // 상품별로 옵션 그룹화
      groupSavingProducts()
      
      return options
    } catch (error) {
      console.error('모든 적금 옵션 조회 실패:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  // 적금 상품을 그룹화하는 함수
  const groupSavingProducts = () => {
    const productMap = new Map()
    
    // 각 옵션을 상품 코드별로 그룹화
    mergedSavingOptions.value.forEach(option => {
      const productCode = option.product.fin_prdt_cd
      
      if (!productMap.has(productCode)) {
        productMap.set(productCode, {
          ...option.product,
          options: [],
          rsrv_types: new Set()
        })
      }
      
      const productData = productMap.get(productCode)
      productData.options.push(option)
      
      if (option.rsrv_type_nm) {
        productData.rsrv_types.add(option.rsrv_type_nm)
      }
    })
    
    // Map을 배열로 변환
    groupedSavingProducts.value = Array.from(productMap.values()).map(product => ({
      ...product,
      rsrv_types: Array.from(product.rsrv_types)
    }))
    
    filteredGroupedSavingProducts.value = [...groupedSavingProducts.value]
  }

  const filterSavingProducts = () => {
    // 옵션 필터링 (기존 로직 유지)
    filteredSavingOptions.value = mergedSavingOptions.value.filter(option => {
      if (selectedSavingBank.value && option.product?.kor_co_nm !== selectedSavingBank.value) {
        return false
      }
      
      if (selectedSavingTerm.value) {
        const saveTrm = parseInt(option.save_trm)
        
        if (selectedSavingTerm.value === 'under12' && saveTrm >= 12) {
          return false
        } else if (selectedSavingTerm.value === '12' && saveTrm !== 12) {
          return false
        } else if (selectedSavingTerm.value === '24' && saveTrm !== 24) {
          return false
        } else if (selectedSavingTerm.value === '36' && saveTrm !== 36) {
          return false
        } else if (selectedSavingTerm.value === '48' && saveTrm !== 48) {
          return false
        } else if (selectedSavingTerm.value === '60' && saveTrm !== 60) {
          return false
        } else if (selectedSavingTerm.value === 'over60' && saveTrm <= 60) {
          return false
        }
      }
      
      if (selectedSavingRsrvType.value && option.rsrv_type_nm !== selectedSavingRsrvType.value) {
        return false
      }
      
      if (savingSearchKeyword.value) {
        const keyword = savingSearchKeyword.value.toLowerCase()
        const productName = option.product?.fin_prdt_nm?.toLowerCase() || ''
        const bankName = option.product?.kor_co_nm?.toLowerCase() || ''
        return productName.includes(keyword) || bankName.includes(keyword)
      }
      
      return true
    })
    
    // 그룹화된 상품 필터링
    filteredGroupedSavingProducts.value = groupedSavingProducts.value.filter(product => {
      if (selectedSavingBank.value && product.kor_co_nm !== selectedSavingBank.value) {
        return false
      }
      
      // 기간 필터가 있는 경우, 해당 기간의 옵션이 하나라도 있는지 확인
      if (selectedSavingTerm.value) {
        const hasMatchingTerm = product.options.some(option => {
          const saveTrm = parseInt(option.save_trm)
          
          if (selectedSavingTerm.value === 'under12' && saveTrm < 12) return true
          if (selectedSavingTerm.value === '12' && saveTrm === 12) return true
          if (selectedSavingTerm.value === '24' && saveTrm === 24) return true
          if (selectedSavingTerm.value === '36' && saveTrm === 36) return true
          if (selectedSavingTerm.value === '48' && saveTrm === 48) return true
          if (selectedSavingTerm.value === '60' && saveTrm === 60) return true
          if (selectedSavingTerm.value === 'over60' && saveTrm > 60) return true
          
          return false
        })
        
        if (!hasMatchingTerm) return false
      }
      
      // 적립 유형 필터 확인
      if (selectedSavingRsrvType.value && !product.rsrv_types.includes(selectedSavingRsrvType.value)) {
        return false
      }
      
      // 검색어 필터 확인
      if (savingSearchKeyword.value) {
        const keyword = savingSearchKeyword.value.toLowerCase()
        const productName = product.fin_prdt_nm.toLowerCase()
        const bankName = product.kor_co_nm.toLowerCase()
        return productName.includes(keyword) || bankName.includes(keyword)
      }
      
      return true
    })
    
    // 정렬 적용
    if (savingSortOption.value) {
      sortSavingProducts(savingSortOption.value)
    }
    
    return filteredGroupedSavingProducts.value
  }

  // 적금 상품 정렬 함수
  const sortSavingProducts = (sortOption) => {
    switch (sortOption) {
      case 'intr_rate_asc':
        filteredGroupedSavingProducts.value.sort((a, b) => {
          // 6개월 또는 12개월 금리 기준으로 정렬 (없으면 가장 짧은 기간)
          const rateA = getRepresentativeRate(a, 'intr_rate')
          const rateB = getRepresentativeRate(b, 'intr_rate')
          return rateA - rateB
        })
        break
      case 'intr_rate_desc':
        filteredGroupedSavingProducts.value.sort((a, b) => {
          const rateA = getRepresentativeRate(a, 'intr_rate')
          const rateB = getRepresentativeRate(b, 'intr_rate')
          return rateB - rateA
        })
        break
      case 'intr_rate2_asc':
        filteredGroupedSavingProducts.value.sort((a, b) => {
          const rateA = getRepresentativeRate(a, 'intr_rate2')
          const rateB = getRepresentativeRate(b, 'intr_rate2')
          return rateA - rateB
        })
        break
      case 'intr_rate2_desc':
        filteredGroupedSavingProducts.value.sort((a, b) => {
          const rateA = getRepresentativeRate(a, 'intr_rate2')
          const rateB = getRepresentativeRate(b, 'intr_rate2')
          return rateB - rateA
        })
        break
      default:
        // 기본 정렬 없음
        break
    }
    return filteredGroupedSavingProducts.value
  }

  // 대표 금리를 가져오는 함수 (12개월 또는 가장 짧은 기간)
  const getRepresentativeRate = (product, rateField) => {
    if (!product.options || product.options.length === 0) {
      return -Infinity
    }
    
    // 12개월 옵션 찾기
    const option12Month = product.options.find(opt => parseInt(opt.save_trm) === 12)
    
    if (option12Month && option12Month[rateField] >= 0) {
      return option12Month[rateField]
    }
    
    // 12개월이 없으면 가장 짧은 기간 옵션의 금리 사용
    const sortedOptions = [...product.options].sort((a, b) => parseInt(a.save_trm) - parseInt(b.save_trm))
    
    for (const option of sortedOptions) {
      if (option[rateField] >= 0) {
        return option[rateField]
      }
    }
    
    return -Infinity
  }

  const saveDepositProducts = async () => {
    loading.value = true
    try {
      const response = await axios.get(`${API_URL}/finance/save-deposit-products/`)
      console.log('정기예금 상품 목록 DB 저장 완료')
      return response.data
    } catch (error) {
      console.error('정기예금 상품 저장 실패:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  const fetchDepositProductOptions = async (finPrdtCd) => {
    try {
      const response = await axios.get(`${API_URL}/finance/deposit-product-options/${finPrdtCd}/`)
      return response.data
    } catch (error) {
      console.error(`${finPrdtCd} 상품의 옵션 조회 실패:`, error)
      return []
    }
  }

  const fetchAllDepositOptions = async () => {
    loading.value = true
    try {
      if (depositProducts.value.length === 0) {
        await fetchDepositProducts()
      }
      
      const options = []
      const promises = depositProducts.value.map(product => 
        fetchDepositProductOptions(product.fin_prdt_cd)
          .then(optionsData => {
            const productOptions = optionsData.map(option => ({
              ...option,
              product: product
            }))
            options.push(...productOptions)
          })
      )
      
      await Promise.allSettled(promises)
      
      mergedDepositOptions.value = options
      filteredDepositOptions.value = options
      
      // 상품별로 옵션 그룹화
      groupDepositProducts()
      
      return options
    } catch (error) {
      console.error('모든 정기예금 옵션 조회 실패:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  // 정기예금 상품을 그룹화하는 함수
  const groupDepositProducts = () => {
    const productMap = new Map()
    
    // 각 옵션을 상품 코드별로 그룹화
    mergedDepositOptions.value.forEach(option => {
      const productCode = option.product.fin_prdt_cd
      
      if (!productMap.has(productCode)) {
        productMap.set(productCode, {
          ...option.product,
          options: []
        })
      }
      
      const productData = productMap.get(productCode)
      productData.options.push(option)
    })
    
    // Map을 배열로 변환
    groupedDepositProducts.value = Array.from(productMap.values())
    
    filteredGroupedDepositProducts.value = [...groupedDepositProducts.value]
  }

  const filterDepositProducts = () => {
    // 옵션 필터링 (기존 로직 유지)
    filteredDepositOptions.value = mergedDepositOptions.value.filter(option => {
      if (selectedDepositBank.value && option.product?.kor_co_nm !== selectedDepositBank.value) {
        return false
      }
      
      if (selectedDepositTerm.value) {
        const saveTrm = parseInt(option.save_trm)
        
        if (selectedDepositTerm.value === 'under12' && saveTrm >= 12) {
          return false
        } else if (selectedDepositTerm.value === '12' && saveTrm !== 12) {
          return false
        } else if (selectedDepositTerm.value === '24' && saveTrm !== 24) {
          return false
        } else if (selectedDepositTerm.value === '36' && saveTrm !== 36) {
          return false
        } else if (selectedDepositTerm.value === '48' && saveTrm !== 48) {
          return false
        } else if (selectedDepositTerm.value === '60' && saveTrm !== 60) {
          return false
        } else if (selectedDepositTerm.value === 'over60' && saveTrm <= 60) {
          return false
        }
      }
      
      if (depositSearchKeyword.value) {
        const keyword = depositSearchKeyword.value.toLowerCase()
        const productName = option.product?.fin_prdt_nm?.toLowerCase() || ''
        const bankName = option.product?.kor_co_nm?.toLowerCase() || ''
        return productName.includes(keyword) || bankName.includes(keyword)
      }
      
      return true
    })
    
    // 그룹화된 상품 필터링
    filteredGroupedDepositProducts.value = groupedDepositProducts.value.filter(product => {
      if (selectedDepositBank.value && product.kor_co_nm !== selectedDepositBank.value) {
        return false
      }
      
      // 기간 필터가 있는 경우, 해당 기간의 옵션이 하나라도 있는지 확인
      if (selectedDepositTerm.value) {
        const hasMatchingTerm = product.options.some(option => {
          const saveTrm = parseInt(option.save_trm)
          
          if (selectedDepositTerm.value === 'under12' && saveTrm < 12) return true
          if (selectedDepositTerm.value === '12' && saveTrm === 12) return true
          if (selectedDepositTerm.value === '24' && saveTrm === 24) return true
          if (selectedDepositTerm.value === '36' && saveTrm === 36) return true
          if (selectedDepositTerm.value === '48' && saveTrm === 48) return true
          if (selectedDepositTerm.value === '60' && saveTrm === 60) return true
          if (selectedDepositTerm.value === 'over60' && saveTrm > 60) return true
          
          return false
        })
        
        if (!hasMatchingTerm) return false
      }
      
      // 검색어 필터 확인
      if (depositSearchKeyword.value) {
        const keyword = depositSearchKeyword.value.toLowerCase()
        const productName = product.fin_prdt_nm.toLowerCase()
        const bankName = product.kor_co_nm.toLowerCase()
        return productName.includes(keyword) || bankName.includes(keyword)
      }
      
      return true
    })
    
    // 정렬 적용
    if (depositSortOption.value) {
      sortDepositProducts(depositSortOption.value)
    }
    
    return filteredGroupedDepositProducts.value
  }

  // 정기예금 상품 정렬 함수
  const sortDepositProducts = (sortOption) => {
    switch (sortOption) {
      case 'intr_rate_asc':
        filteredGroupedDepositProducts.value.sort((a, b) => {
          // 6개월 또는 12개월 금리 기준으로 정렬 (없으면 가장 짧은 기간)
          const rateA = getRepresentativeRate(a, 'intr_rate')
          const rateB = getRepresentativeRate(b, 'intr_rate')
          return rateA - rateB
        })
        break
      case 'intr_rate_desc':
        filteredGroupedDepositProducts.value.sort((a, b) => {
          const rateA = getRepresentativeRate(a, 'intr_rate')
          const rateB = getRepresentativeRate(b, 'intr_rate')
          return rateB - rateA
        })
        break
      case 'intr_rate2_asc':
        filteredGroupedDepositProducts.value.sort((a, b) => {
          const rateA = getRepresentativeRate(a, 'intr_rate2')
          const rateB = getRepresentativeRate(b, 'intr_rate2')
          return rateA - rateB
        })
        break
      case 'intr_rate2_desc':
        filteredGroupedDepositProducts.value.sort((a, b) => {
          const rateA = getRepresentativeRate(a, 'intr_rate2')
          const rateB = getRepresentativeRate(b, 'intr_rate2')
          return rateB - rateA
        })
        break
      default:
        // 기본 정렬 없음
        break
    }
    return filteredGroupedDepositProducts.value
  }

  const saveSavingProducts = async () => {
    loading.value = true
    try {
      const response = await axios.get(`${API_URL}/finance/save-saving-products/`)
      console.log('적금 상품 목록 DB 저장 완료')
      return response.data
    } catch (error) {
      console.error('적금 상품 저장 실패:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  return {
    API_URL,
    loading,
    
    savingProducts,
    depositProducts,
    depositOptions,
    mergedDepositOptions,
    filteredDepositOptions,
    groupedDepositProducts,
    filteredGroupedDepositProducts,
    depositBankList,
    selectedDepositBank,
    selectedDepositTerm,
    depositSearchKeyword,
    depositSortOption,
    saveDepositProducts,
    fetchDepositProducts,
    fetchDepositProductOptions,
    fetchAllDepositOptions,
    filterDepositProducts,
    sortDepositProducts,
    
    savingOptions,
    mergedSavingOptions,
    filteredSavingOptions,
    groupedSavingProducts,
    filteredGroupedSavingProducts,
    savingBankList,
    savingRsrvTypeList,
    selectedSavingBank,
    selectedSavingTerm,
    selectedSavingRsrvType,
    savingSearchKeyword,
    savingSortOption,
    saveSavingProducts,
    fetchSavingProducts,
    fetchSavingProductOptions,
    fetchAllSavingOptions,
    filterSavingProducts,
    sortSavingProducts,
    getRepresentativeRate
  }
}, { persist: true })
