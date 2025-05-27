<template>
  <div class="bank-search-container">
    <!-- 헤더 -->
    <div class="header">
      <div class="back-link" @click="goBack">← 뒤로가기</div>
      <h1>근처 은행 찾기</h1>
      <p>원하는 지역과 은행을 선택하여 주변 은행을 찾아보세요</p>
    </div>

    <!-- 메인 컨텐츠 -->
    <div class="main-content">
      <!-- 사이드바 -->
      <div class="sidebar">
        <div class="search-section">
          <h3>지역 및 은행 검색</h3>
          
          <!-- 광역시/도 선택 -->
          <div class="form-group">
            <label for="sido">광역시/도 선택</label>
            <select id="sido" v-model="selectedSido" @change="changeSigungu" class="form-select">
              <option value="">광역시/도 선택</option>
              <option v-for="region in mapInfo" :key="region.name" :value="region.name">
                {{ region.name }}
              </option>
            </select>
          </div>

          <!-- 시/군/구 선택 -->
          <div class="form-group">
            <label for="sigungu">시/군/구 선택</label>
            <select id="sigungu" v-model="selectedSigungu" class="form-select">
              <option value="">시/군/구 선택</option>
              <option v-for="country in availableCountries" :key="country" :value="country">
                {{ country }}
              </option>
            </select>
          </div>

          <!-- 은행 선택 -->
          <div class="form-group">
            <label for="bank">은행 선택 <span style="color:#dc2626;">*</span></label>
            <select id="bank" v-model="selectedBank" class="form-select">
              <option value="">은행을 선택해주세요 (필수)</option>
              <option v-for="bank in bankInfo" :key="bank" :value="bank">
                {{ bank }}
              </option>
            </select>
            <small class="help-text" style="color:#dc2626;">정확한 검색을 위해 은행 선택이 필수입니다.</small>
          </div>

          <!-- 검색 버튼 -->
          <button @click="searchBanks" class="search-btn" :disabled="loading">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" d="m21 21-5.197-5.197m0 0A7.5 7.5 0 1 0 5.196 5.196a7.5 7.5 0 0 0 10.607 10.607Z" />
            </svg>
            {{ loading ? '검색 중...' : '검색' }}
          </button>

          <!-- 현재 위치 버튼 -->
          <button @click="getCurrentLocation" class="location-btn" :disabled="loading">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" d="M15 10.5a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z" />
              <path stroke-linecap="round" stroke-linejoin="round" d="M19.5 10.5c0 7.142-7.5 11.25-7.5 11.25S4.5 17.642 4.5 17.642 4.5 10.5a7.5 7.5 0 1 1 15 0Z" />
            </svg>
            {{ loading ? '위치 검색 중...' : 'GPS 위치 찾기' }}
          </button>

          <!-- 지도 클릭 위치 설정 버튼 -->
          <button @click="showManualLocationInput" class="manual-location-btn">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" d="M15.042 21.672 13.684 16.6m0 0-2.51 2.225.569-9.47 5.227 7.917-3.286-.672Zm-7.518-.267A8.25 8.25 0 1 1 20.25 10.5M8.288 14.212A5.25 5.25 0 1 1 17.25 10.5" />
            </svg>
            지도 클릭으로 위치 설정
          </button>
        </div>

        <!-- 구분선 -->
        <div class="divider"></div>

        <!-- 위치 서비스 안내 -->
        <div class="info-section">
          <h3>💡 위치 설정 가이드</h3>
          <div class="info-content">
            <ul class="tip-list">
              <li>GPS 버튼으로 자동 위치 감지</li>
              <li>지도 클릭으로 수동 위치 설정</li>
              <li>실외에서 GPS 신호가 강합니다</li>
              <li>WiFi 없어도 GPS로 위치 추적</li>
              <li>정확도 낮으면 여러 번 시도</li>
            </ul>
          </div>
        </div>

        <!-- 구분선 -->
        <div class="divider"></div>

        <!-- 경로 탐색 옵션 -->
        <div class="route-section">
          <h3>경로 탐색</h3>
          <div class="form-group">
            <label for="transport">이동 수단 선택</label>
            <select id="transport" v-model="selectedTransport" class="form-select">
              <option value="CAR">🚗 자동차</option>
              <option value="FOOT">🚶 도보</option>
              <option value="BICYCLE">🚲 자전거</option>
              <option value="PUBLICTRANSIT">🚆 대중교통</option>
            </select>
            <small class="help-text">원하는 이동 수단으로 경로를 확인할 수 있습니다.</small>
          </div>
        </div>
      </div>

      <!-- 지도 영역 -->
      <div class="map-container">
        <div id="map" ref="mapContainer"></div>
        
        <!-- 로딩 오버레이 -->
        <div v-if="loading" class="loading-overlay">
          <div class="loading-spinner"></div>
          <p>검색 중...</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { mapInfo, bankInfo } from '../data/mapData.js'
import { showSuccess, showError, showWarning, showInfo } from '@/components/NotificationSystem.vue'
import { showConfirm } from '@/components/ConfirmDialog.vue'

const router = useRouter()

// 반응형 데이터
const selectedSido = ref('')
const selectedSigungu = ref('')
const selectedBank = ref('')
const selectedTransport = ref('CAR')
const loading = ref(false)
const mapContainer = ref(null)

// 지도 관련 변수
let map = null
let markers = []
let infowindow = null
let polyline = null
let startMarker = null
let endMarker = null
let routeInfoWindow = null
let currentPosition = null
let watchId = null // 위치 추적 ID
let currentLocationInfoWindow = null // 현재 위치 정보창

// 환경변수에서 API 키 가져오기
const KAKAO_MAP_API_KEY = import.meta.env.VITE_KAKAO_MAP_API_KEY
const KAKAO_REST_API_KEY = import.meta.env.VITE_KAKAO_REST_API_KEY

// 컴퓨티드 속성
const availableCountries = computed(() => {
  if (!selectedSido.value) return []
  const region = mapInfo.find(r => r.name === selectedSido.value)
  return region ? region.countries : []
})

// 메서드
const goBack = () => {
  router.go(-1)
}

const changeSigungu = () => {
  selectedSigungu.value = ''
}

// 현재 위치 가져오기 (WiFi 없는 환경 개선)
const getCurrentLocation = async (retryCount = 0) => {
  // 매개변수 유효성 검사
  if (typeof retryCount !== 'number' || retryCount < 0) {
    retryCount = 0
  }
  if (!navigator.geolocation) {
    showError('이 브라우저에서는 위치 서비스를 지원하지 않습니다.')
    return
  }

  // 로딩 표시
  loading.value = true
  
  // 단계별 위치 옵션 (WiFi 없는 환경 고려)
  const attempts = [
    {
      name: 'GPS 고정밀 모드',
      options: {
        enableHighAccuracy: true,
        timeout: 30000,        // 30초로 증가 (GPS 신호 대기)
        maximumAge: 300000     // 5분까지 캐시 허용
      }
    },
    {
      name: '네트워크 기반 모드',
      options: {
        enableHighAccuracy: false,
        timeout: 15000,
        maximumAge: 60000
      }
    },
    {
      name: '빠른 대략적 위치 모드',
      options: {
        enableHighAccuracy: false,
        timeout: 8000,
        maximumAge: 600000    // 10분까지 캐시 허용
      }
    }
  ]

  // 안전한 인덱스 계산 및 유효성 검사
  const attemptIndex = Math.min(retryCount, attempts.length - 1)
  const currentAttempt = attempts[attemptIndex]
  
  // currentAttempt가 undefined인 경우 방어 코드
  if (!currentAttempt) {
    console.error('위치 설정 정보가 올바르지 않습니다.')
    loading.value = false
    showError('위치 서비스를 초기화하는 중 오류가 발생했습니다. 페이지를 새로고침해주세요.')
    return
  }
  
  console.log(`위치 정보 요청 중... (${currentAttempt.name}, 시도: ${retryCount + 1}/${attempts.length})`)
  
  navigator.geolocation.getCurrentPosition(
    (position) => {
      loading.value = false
      
      const lat = position.coords.latitude
      const lng = position.coords.longitude
      const accuracy = position.coords.accuracy // 정확도 (미터 단위)
      
      console.log(`위치 정보 수신 완료 (${currentAttempt?.name || '알 수 없는 모드'}):`)
      console.log(`- 위도: ${lat}`)
      console.log(`- 경도: ${lng}`)
      console.log(`- 정확도: ${accuracy}m`)
      
      currentPosition = { lat, lng, accuracy }
      
      // 지도 중심을 현재 위치로 이동
      const moveLatLon = new kakao.maps.LatLng(lat, lng)
      map.setCenter(moveLatLon)
      map.setLevel(3) // 더 자세한 레벨로 설정
      
      // 기존 현재 위치 마커 및 정보창 제거
      if (window.currentLocationMarker) {
        window.currentLocationMarker.setMap(null)
        window.currentLocationMarker = null
      }
      if (currentLocationInfoWindow) {
        currentLocationInfoWindow.close()
        currentLocationInfoWindow = null
      }
      
      // 현재 위치 마커 표시 (빨간색으로 구분)
      const currentMarker = new kakao.maps.Marker({
        position: moveLatLon,
        map: map,
        title: '현재 위치',
        image: new kakao.maps.MarkerImage(
          'https://t1.daumcdn.net/localimg/localimages/07/mapapidoc/marker_red.png',
          new kakao.maps.Size(64, 69),
          { offset: new kakao.maps.Point(27, 69) }
        )
      })
      
      // 전역 변수로 저장 (나중에 제거하기 위해)
      window.currentLocationMarker = currentMarker
      
      // 정확도 표시를 포함한 정보창
      let accuracyText = ''
      let modeText = ''
      
      if (accuracy < 50) {
        accuracyText = `<span style="color:#10b981;">정확도 매우 좋음 (±${Math.round(accuracy)}m)</span>`
        modeText = '🟢 GPS 신호 양호'
      } else if (accuracy < 200) {
        accuracyText = `<span style="color:#f59e0b;">정확도 보통 (±${Math.round(accuracy)}m)</span>`
        modeText = '🟡 네트워크 기반'
      } else {
        accuracyText = `<span style="color:#ef4444;">정확도 낮음 (±${Math.round(accuracy)}m)</span>`
        modeText = '🔴 대략적 위치'
      }
      
      const iwContent = `
        <div style="padding:12px;padding-bottom:16px;max-width:240px;min-width:220px;text-align:center;background:white;color:#1f2937;border-radius:8px;box-shadow:0 2px 8px rgba(0,0,0,0.15);overflow:hidden;">
          <div style="margin-bottom:8px;">
            <strong style="color:#dc2626;font-size:14px;">📍 현재 위치</strong>
          </div>
          <div style="margin-bottom:8px;line-height:1.4;">
            <small style="color:#6b7280;font-size:12px;display:block;">${modeText}</small>
            <small style="color:#6b7280;font-size:11px;display:block;">위도: ${lat.toFixed(6)}</small>
            <small style="color:#6b7280;font-size:11px;display:block;">경도: ${lng.toFixed(6)}</small>
          </div>
          <div style="margin-bottom:10px;font-size:11px;">${accuracyText}</div>
          <div style="display:flex;flex-direction:column;gap:6px;">
            <button onclick="refreshCurrentLocation()" 
                    style="width:100%;padding:6px 8px;background:#3b82f6;color:white;border:none;border-radius:6px;cursor:pointer;font-size:11px;transition:background 0.2s;">
              🔄 위치 새로고침
            </button>
            <button onclick="showManualLocationInput()" 
                    style="width:100%;padding:6px 8px;background:#6b7280;color:white;border:none;border-radius:6px;cursor:pointer;font-size:11px;transition:background 0.2s;">
              🖱️ 수동 설정
            </button>
          </div>
        </div>
      `
      
      currentLocationInfoWindow = new kakao.maps.InfoWindow({
        content: iwContent
      })
      
      kakao.maps.event.addListener(currentMarker, 'click', () => {
        currentLocationInfoWindow.open(map, currentMarker)
      })
      
      // 정확도에 따른 안내
      if (accuracy > 500) {
        showWarning(`위치를 감지했지만 정확도가 매우 낮습니다 (±${Math.round(accuracy)}m).\n\n더 정확한 위치를 위해:\n• 실외로 나가서 다시 시도해보세요\n• 건물 사이나 지하에서는 GPS 신호가 약할 수 있습니다\n• 수동으로 위치를 설정할 수도 있습니다`)
      } else if (accuracy > 200) {
        console.log(`위치 정확도 낮음: ±${Math.round(accuracy)}m (WiFi 없는 환경에서는 정상적입니다)`)
      } else {
        console.log(`위치 정확도 양호: ±${Math.round(accuracy)}m`)
      }
      
      // 위치 추적 시작 (선택적)
      startLocationTracking()
    },
    (error) => {
      console.error(`위치 서비스 오류 (${currentAttempt?.name || '알 수 없는 모드'}):`, error)
      
      // 재시도 로직
      if (retryCount < attempts.length - 1) {
        console.log(`다음 방법으로 재시도... (${retryCount + 1}/${attempts.length})`)
        setTimeout(() => {
          getCurrentLocation(retryCount + 1)
        }, 1000)
        return
      }
      
      // 모든 시도 실패
      loading.value = false
      
      let errorMessage = 'WiFi 없는 환경에서 위치를 찾을 수 없습니다.'
      let suggestion = ''
      
      switch(error.code) {
        case error.PERMISSION_DENIED:
          errorMessage = '위치 권한이 거부되었습니다.'
          suggestion = '브라우저 설정에서 위치 권한을 허용하고 다시 시도해주세요.'
          break
        case error.POSITION_UNAVAILABLE:
          errorMessage = 'GPS 신호를 받을 수 없습니다.'
          suggestion = '실외로 나가서 다시 시도하거나, 수동으로 위치를 설정해주세요.'
          break
        case error.TIMEOUT:
          errorMessage = 'GPS 신호 대기 시간이 초과되었습니다.'
          suggestion = '실외에서 다시 시도하거나, 수동으로 위치를 설정해주세요.'
          break
      }
      
      console.error('모든 위치 서비스 시도 실패')
      
      // 지도 클릭 위치 설정 옵션 제공
      showConfirm(`${errorMessage}\n${suggestion}\n\n지도 클릭으로 위치를 설정하시겠습니까?`)
        .then((userChoice) => {
          if (userChoice) {
            showManualLocationInput()
          }
        })
        .catch((error) => {
          console.log('사용자가 확인 다이얼로그를 취소했습니다.')
        })
    },
    currentAttempt?.options || {
      enableHighAccuracy: false,
      timeout: 10000,
      maximumAge: 60000
    }
  )
}

// 위치 추적 시작 (더 정확한 실시간 위치)
const startLocationTracking = () => {
  if (!navigator.geolocation) return
  
  // 기존 추적이 있다면 중지
  if (watchId) {
    navigator.geolocation.clearWatch(watchId)
  }
  
  const trackingOptions = {
    enableHighAccuracy: true,
    timeout: 10000,
    maximumAge: 30000 // 30초마다 위치 업데이트
  }
  
  watchId = navigator.geolocation.watchPosition(
    (position) => {
      const newLat = position.coords.latitude
      const newLng = position.coords.longitude
      const newAccuracy = position.coords.accuracy
      
      // 이전 위치와 비교하여 유의미한 변화가 있을 때만 업데이트
      if (currentPosition) {
        const distance = getDistance(
          currentPosition.lat, currentPosition.lng,
          newLat, newLng
        ) * 1000 // 미터 단위로 변환
        
        // 50미터 이상 이동했거나 정확도가 현저히 개선된 경우에만 업데이트
        if (distance > 50 || (newAccuracy < 100 && position.coords.accuracy < currentPosition.accuracy)) {
          console.log(`위치 업데이트: ${distance.toFixed(0)}m 이동, 정확도: ±${Math.round(newAccuracy)}m`)
          
          currentPosition = { lat: newLat, lng: newLng, accuracy: newAccuracy }
          
          // 현재 위치 마커 업데이트
          if (window.currentLocationMarker) {
            const newPosition = new kakao.maps.LatLng(newLat, newLng)
            window.currentLocationMarker.setPosition(newPosition)
            
            // 정보창이 열려있다면 닫기 (위치가 변경되었으므로)
            if (currentLocationInfoWindow) {
              currentLocationInfoWindow.close()
            }
          }
        }
      }
    },
    (error) => {
      console.log('위치 추적 중 오류:', error.message)
      // 추적 실패해도 조용히 처리 (사용자에게 알리지 않음)
    },
    trackingOptions
  )
  
  console.log('위치 추적 시작됨')
}

// 위치 추적 중지
const stopLocationTracking = () => {
  if (watchId) {
    navigator.geolocation.clearWatch(watchId)
    watchId = null
    console.log('위치 추적 중지됨')
  }
}

// 지도 클릭 모드 상태
let mapClickMode = false

// 수동 위치 설정 (지도 클릭 모드)
const showManualLocationInput = () => {
  if (mapClickMode) {
      // 클릭 모드 해제
  mapClickMode = false
  showInfo('지도 클릭 모드가 해제되었습니다.')
  
  // 지도 스타일 원래대로
    if (map) {
      map.getNode().style.cursor = 'default'
    }
    return
  }
  
  // 클릭 모드 활성화
  mapClickMode = true
  showInfo('지도 클릭 모드가 활성화되었습니다.\n지도에서 원하는 위치를 클릭하세요.\n다시 버튼을 누르면 해제됩니다.')
  
  // 지도 커서 변경
  if (map) {
    map.getNode().style.cursor = 'crosshair'
  }
}

// 지도 클릭으로 위치 설정
const setLocationByClick = (lat, lng) => {
  console.log(`지도 클릭 위치 설정: 위도 ${lat}, 경도 ${lng}`)
  
  currentPosition = { lat, lng, accuracy: 100, manual: true }
  
  // 지도 중심을 클릭된 위치로 이동
  const moveLatLon = new kakao.maps.LatLng(lat, lng)
  map.setCenter(moveLatLon)
  map.setLevel(4) // 적당한 범위로 설정
  
  // 기존 현재 위치 마커 및 정보창 제거 (모든 위치 마커 제거)
  if (window.currentLocationMarker) {
    window.currentLocationMarker.setMap(null)
    window.currentLocationMarker = null
  }
  if (currentLocationInfoWindow) {
    currentLocationInfoWindow.close()
    currentLocationInfoWindow = null
  }
  
  // 클릭 위치 마커 표시 (빨간색으로 구분)
  const manualMarker = new kakao.maps.Marker({
    position: moveLatLon,
    map: map,
    title: '클릭으로 설정한 위치',
    image: new kakao.maps.MarkerImage(
      'https://t1.daumcdn.net/localimg/localimages/07/mapapidoc/marker_red.png',
      new kakao.maps.Size(64, 69),
      { offset: new kakao.maps.Point(27, 69) }
    )
  })
  
  // 전역 변수로 저장
  window.currentLocationMarker = manualMarker
  
  // 역 지오코딩으로 주소 정보 가져오기
  const geocoder = new kakao.maps.services.Geocoder()
  geocoder.coord2Address(lng, lat, (result, status) => {
    let addressText = '주소 정보 없음'
    
    if (status === kakao.maps.services.Status.OK && result[0]) {
      addressText = result[0].address ? result[0].address.address_name : result[0].road_address?.address_name || '주소 정보 없음'
    }
    
    const iwContent = `
      <div style="padding:12px;padding-bottom:16px;max-width:240px;min-width:220px;text-align:center;background:white;color:#1f2937;border-radius:8px;box-shadow:0 2px 8px rgba(0,0,0,0.15);overflow:hidden;">
        <div style="margin-bottom:8px;">
          <strong style="color:#7c3aed;font-size:14px;">📍 클릭으로 설정한 위치</strong>
        </div>
        <div style="margin-bottom:8px;line-height:1.4;">
          <small style="color:#6b7280;font-size:12px;display:block;">🖱️ 지도 클릭 설정</small>
          <small style="color:#6b7280;font-size:11px;display:block;word-break:keep-all;">${addressText}</small>
          <small style="color:#6b7280;font-size:11px;display:block;">위도: ${lat.toFixed(6)}</small>
          <small style="color:#6b7280;font-size:11px;display:block;">경도: ${lng.toFixed(6)}</small>
        </div>
        <div style="margin-bottom:10px;font-size:11px;">
          <span style="color:#7c3aed;">✅ 클릭 설정됨</span>
        </div>
        <div style="display:flex;flex-direction:column;gap:6px;">
          <button onclick="refreshCurrentLocation()" 
                  style="width:100%;padding:6px 8px;background:#3b82f6;color:white;border:none;border-radius:6px;cursor:pointer;font-size:11px;transition:background 0.2s;">
            🔄 GPS 재시도
          </button>
          <button onclick="showManualLocationInput()" 
                  style="width:100%;padding:6px 8px;background:#7c3aed;color:white;border:none;border-radius:6px;cursor:pointer;font-size:11px;transition:background 0.2s;">
            🖱️ 클릭 모드
          </button>
        </div>
      </div>
    `
    
    currentLocationInfoWindow = new kakao.maps.InfoWindow({
      content: iwContent
    })
    
    kakao.maps.event.addListener(manualMarker, 'click', () => {
      currentLocationInfoWindow.open(map, manualMarker)
    })
    
    // 자동으로 정보창 표시
    currentLocationInfoWindow.open(map, manualMarker)
  })
  
  // 클릭 모드 해제
  mapClickMode = false
  if (map) {
    map.getNode().style.cursor = 'default'
  }
  
  showSuccess(`위치가 설정되었습니다!\n\n이제 주변 은행을 검색할 수 있습니다.`)
}

// 은행 검색
const searchBanks = async () => {
  // 은행 선택 필수 체크
  if (!selectedBank.value) {
    showWarning('은행을 선택해주세요.\n정확한 검색을 위해 은행 선택이 필요합니다.')
    return
  }

  const queryParts = []
  if (selectedSido.value) queryParts.push(selectedSido.value)
  if (selectedSigungu.value) queryParts.push(selectedSigungu.value)
  
  // 은행 키워드를 필수로 포함
  queryParts.push(selectedBank.value)
  
  const query = queryParts.join(' ')
  
  console.log('은행 검색 쿼리:', query)

  loading.value = true
  
  try {
    // services 라이브러리는 메인 스크립트에서 이미 로드됨
    const ps = new kakao.maps.services.Places()
    ps.keywordSearch(query, (data, status) => {
      loading.value = false
      
      if (status === kakao.maps.services.Status.OK) {
        // 기존 마커 제거
        markers.forEach(marker => marker.setMap(null))
        markers = []

        const bounds = new kakao.maps.LatLngBounds()

        // 은행 관련 키워드로 필터링
        const bankKeywords = ['은행', '지점', 'ATM', '금고', '금융']
        const filteredData = data.filter(place => {
          // 장소명이나 카테고리에 은행 관련 키워드가 포함되어야 함
          const placeName = place.place_name.toLowerCase()
          const categoryName = place.category_name ? place.category_name.toLowerCase() : ''
          
          return bankKeywords.some(keyword => 
            placeName.includes(keyword) || 
            categoryName.includes(keyword) ||
            categoryName.includes('bank') ||
            placeName.includes('bank')
          )
        })

        console.log(`전체 검색 결과: ${data.length}개, 은행 필터링 후: ${filteredData.length}개`)

        filteredData.forEach(place => {
          const position = new kakao.maps.LatLng(place.y, place.x)
          
          // 선택된 시군구가 있다면 해당 지역만 필터링
          if (!selectedSigungu.value || place.address_name.includes(selectedSigungu.value)) {
            const marker = new kakao.maps.Marker({
              map: map,
              position: position,
              image: new kakao.maps.MarkerImage(
                'https://t1.daumcdn.net/localimg/localimages/07/mapapidoc/markerStar.png',
                new kakao.maps.Size(24, 35),
                { offset: new kakao.maps.Point(12, 35) }
              )
            })
            markers.push(marker)

            // 마커 클릭 이벤트
            kakao.maps.event.addListener(marker, 'click', () => {
              const iwContent = `
                <div style="position:relative;margin:0;padding-bottom:5px;">
                  <div style="position:relative;padding:14px;max-width:220px;min-width:200px;font-size:13px;background:linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);color:#1f2937;border-radius:12px;box-shadow:0 4px 16px rgba(0,0,0,0.12);border:1px solid #e2e8f0;overflow:hidden;">
                    <!-- 상단 헤더 -->
                    <div style="margin-bottom:10px;border-bottom:1px solid #e2e8f0;padding-bottom:8px;">
                      <div style="display:flex;align-items:center;gap:6px;margin-bottom:4px;">
                        <span style="font-size:16px;">🏦</span>
                        <strong style="font-size:13px;color:#1e40af;display:block;line-height:1.3;word-break:keep-all;font-weight:600;">${place.place_name}</strong>
                      </div>
                    </div>
                    
                    <!-- 주소 및 연락처 정보 -->
                    <div style="margin-bottom:12px;">
                      <div style="display:flex;align-items:flex-start;gap:4px;margin-bottom:6px;">
                        <span style="font-size:10px;color:#6b7280;margin-top:1px;">📍</span>
                        <p style="margin:0;color:#6b7280;font-size:11px;line-height:1.4;word-break:keep-all;flex:1;">${place.address_name}</p>
                      </div>
                      ${place.phone ? `
                        <div style="display:flex;align-items:center;gap:4px;">
                          <span style="font-size:10px;color:#6b7280;">📞</span>
                          <p style="margin:0;color:#6b7280;font-size:11px;">${place.phone}</p>
                        </div>
                      ` : ''}
                    </div>
                    
                    <!-- 버튼 영역 -->
                    <div style="display:flex;flex-direction:column;gap:6px;">
                      <button onclick="findRoute(${place.y}, ${place.x}, '${place.place_name}')" 
                              style="width:100%;padding:8px 12px;background:linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);color:white;border:none;border-radius:8px;cursor:pointer;font-weight:500;font-size:11px;transition:all 0.2s;box-shadow:0 2px 4px rgba(59,130,246,0.3);"
                              onmouseover="this.style.transform='translateY(-1px)';this.style.boxShadow='0 4px 8px rgba(59,130,246,0.4)'"
                              onmouseout="this.style.transform='translateY(0)';this.style.boxShadow='0 2px 4px rgba(59,130,246,0.3)'">
                        🚗 길찾기
                      </button>
                      <button onclick="openKakaoMapRoute(${place.y}, ${place.x}, '${place.place_name}')" 
                              style="width:100%;padding:6px 12px;background:linear-gradient(135deg, #9333ea 0%, #7c3aed 100%);color:white;border:none;border-radius:8px;cursor:pointer;font-size:10px;transition:all 0.2s;box-shadow:0 2px 4px rgba(147,51,234,0.3);"
                              onmouseover="this.style.transform='translateY(-1px)';this.style.boxShadow='0 4px 8px rgba(147,51,234,0.4)'"
                              onmouseout="this.style.transform='translateY(0)';this.style.boxShadow='0 2px 4px rgba(147,51,234,0.3)'">
                        📱 카카오맵에서 정확한 경로 보기
                      </button>
                    </div>
                  </div>
                  
                  <!-- 말풍선 꼬리 -->
                  <div style="position:absolute;bottom:-8px;left:50%;transform:translateX(-50%);width:0;height:0;border-left:8px solid transparent;border-right:8px solid transparent;border-top:8px solid #e2e8f0;"></div>
                  <div style="position:absolute;bottom:-7px;left:50%;transform:translateX(-50%);width:0;height:0;border-left:7px solid transparent;border-right:7px solid transparent;border-top:7px solid #ffffff;"></div>
                </div>
              `
              
              // 기존 열린 정보창 닫기
              if (infowindow) {
                infowindow.close()
              }
              
              // 새로운 정보창 생성 (위치 조정)
              const customInfoWindow = new kakao.maps.InfoWindow({
                content: iwContent,
                removable: false,
                zIndex: 10
              })
              
              // 정보창 열기
              customInfoWindow.open(map, marker)
              
              // 지도 중심을 마커 위치로 부드럽게 이동
              const markerPosition = marker.getPosition()
              const offsetLat = markerPosition.getLat() - 0.001 // 약간 아래쪽으로 오프셋
              const offsetPosition = new kakao.maps.LatLng(offsetLat, markerPosition.getLng())
              map.panTo(offsetPosition)
              
              // infowindow 참조 업데이트
              infowindow = customInfoWindow
            })

            bounds.extend(position)
          }
        })

        if (markers.length > 0) {
          map.setBounds(bounds)
        } else {
          showWarning('해당 지역에서 검색 결과를 찾을 수 없습니다.')
        }
      } else {
        showWarning('검색 결과가 없습니다.')
      }
    })
  } catch (error) {
    loading.value = false
    console.error('은행 검색 중 오류 발생:', error)
    showError('은행 검색 중 오류가 발생했습니다. 다시 시도해주세요.')
  }
}

// 경로 찾기 함수
const findRoute = (destLat, destLng, placeName) => {
  if (!currentPosition) {
    showWarning('먼저 현재 위치를 설정해주세요.')
    getCurrentLocation()
    return
  }

  clearRoute()

  const origin = currentPosition
  const destination = { lat: destLat, lng: destLng }
  
  const originPosition = new kakao.maps.LatLng(origin.lat, origin.lng)
  const destinationPosition = new kakao.maps.LatLng(destination.lat, destination.lng)
  
  // 출발지 마커
  startMarker = new kakao.maps.Marker({
    position: originPosition,
    map: map,
    title: '현재 위치'
  })
  
  // 도착지 마커
  endMarker = new kakao.maps.Marker({
    position: destinationPosition,
    map: map,
    title: placeName
  })
  
  // 이동 수단별 경로 검색
  switch (selectedTransport.value) {
    case 'CAR':
      findCarRoute(origin, destination, placeName)
      break
    case 'FOOT':
      findStraightLineRoute(originPosition, destinationPosition, 'FOOT', placeName)
      break
    case 'BICYCLE':
      findStraightLineRoute(originPosition, destinationPosition, 'BICYCLE', placeName)
      break
    case 'PUBLICTRANSIT':
      findPublicTransitRoute(origin, destination, placeName)
      break
  }
}

// 기존 경로 초기화
const clearRoute = () => {
  if (polyline) {
    polyline.setMap(null)
    polyline = null
  }
  if (startMarker) {
    startMarker.setMap(null)
    startMarker = null
  }
  if (endMarker) {
    endMarker.setMap(null)
    endMarker = null
  }
  if (routeInfoWindow) {
    routeInfoWindow.close()
    routeInfoWindow = null
  }
}

// 자동차 경로 찾기
const findCarRoute = async (origin, destination, placeName) => {
  try {
    const response = await fetch(
      `https://apis-navi.kakaomobility.com/v1/directions?origin=${origin.lng},${origin.lat}&destination=${destination.lng},${destination.lat}`,
      {
        method: 'GET',
        headers: {
          'Authorization': `KakaoAK ${KAKAO_REST_API_KEY}`,
          'Content-Type': 'application/json'
        }
      }
    )

    if (!response.ok) throw new Error(response.status)
    
    const data = await response.json()
    
    // 경로 좌표 추출
    const linePath = data.routes[0].sections[0].roads.flatMap(road =>
      road.vertexes.reduce((acc, val, idx, arr) => {
        if (idx % 2 === 0) {
          acc.push(new kakao.maps.LatLng(arr[idx + 1], val))
        }
        return acc
      }, [])
    )
    
    // 경로 그리기
    polyline = new kakao.maps.Polyline({
      path: linePath,
      strokeWeight: 5,
      strokeColor: '#FF0000',
      strokeOpacity: 0.7,
      strokeStyle: 'solid'
    })
    polyline.setMap(map)
    
    // 지도 범위 재설정
    const bounds = new kakao.maps.LatLngBounds()
    bounds.extend(new kakao.maps.LatLng(origin.lat, origin.lng))
    bounds.extend(new kakao.maps.LatLng(destination.lat, destination.lng))
    linePath.forEach(pt => bounds.extend(pt))
    map.setBounds(bounds)
    
    // 경로 정보 표시
    const distance = data.routes[0].summary.distance
    const duration = data.routes[0].summary.duration
    
    routeInfoWindow = new kakao.maps.InfoWindow({
      position: new kakao.maps.LatLng(origin.lat, origin.lng),
      content: `
        <div style="padding:12px;padding-bottom:18px;max-width:240px;min-width:220px;font-size:13px;text-align:center;background:white;color:#1f2937;border-radius:8px;box-shadow:0 2px 8px rgba(0,0,0,0.15);overflow:hidden;">
          <div style="margin-bottom:8px;">
            <strong style="color:#111827;font-size:14px;">🚗 ${placeName}까지</strong>
          </div>
          <div style="margin-bottom:10px;line-height:1.4;">
            <span style="color:#6b7280;font-size:12px;display:block;">거리: ${(distance / 1000).toFixed(1)}km</span>
            <span style="color:#6b7280;font-size:12px;display:block;">예상 시간: ${Math.floor(duration / 60)}분</span>
          </div>
          <button onclick="openKakaoMapRoute(${destination.lat}, ${destination.lng}, '${placeName}')" 
                  style="width:100%;padding:6px 12px;background:#9B59B6;color:white;border:none;border-radius:6px;cursor:pointer;font-size:11px;transition:background 0.2s;">
            📱 카카오맵에서 정확한 경로 보기
          </button>
        </div>
      `
    })
    routeInfoWindow.open(map, startMarker)
  } catch (error) {
    console.error('자동차 경로 오류:', error)
    const originPosition = new kakao.maps.LatLng(origin.lat, origin.lng)
    const destinationPosition = new kakao.maps.LatLng(destination.lat, destination.lng)
    findStraightLineRoute(originPosition, destinationPosition, 'CAR', placeName)
  }
}

// 직선 경로 표시
const findStraightLineRoute = (originPosition, destinationPosition, mode, placeName) => {
  const straightLine = [originPosition, destinationPosition]
  
  let strokeColor = '#999999'
  let emoji = '🚗'
  let modeName = '자동차'
  let speed = 40

  switch(mode) {
    case 'FOOT':
      strokeColor = '#3498DB'
      emoji = '🚶'
      modeName = '도보'
      speed = 4
      break
    case 'BICYCLE':
      strokeColor = '#27AE60'
      emoji = '🚲'
      modeName = '자전거'
      speed = 15
      break
    case 'CAR':
      strokeColor = '#FF0000'
      emoji = '🚗'
      modeName = '자동차'
      speed = 40
      break
  }
  
  polyline = new kakao.maps.Polyline({
    path: straightLine,
    strokeWeight: 5,
    strokeColor: strokeColor,
    strokeOpacity: 0.8,
    strokeStyle: mode === 'CAR' ? 'dashed' : 'solid'
  })
  polyline.setMap(map)
  
  const bounds = new kakao.maps.LatLngBounds()
  bounds.extend(originPosition)
  bounds.extend(destinationPosition)
  map.setBounds(bounds)
  
  // 직선 거리 계산
  const distance = getDistance(
    originPosition.getLat(), originPosition.getLng(),
    destinationPosition.getLat(), destinationPosition.getLng()
  )
  
  const timeHours = distance / speed
  const timeMinutes = Math.ceil(timeHours * 60)
  
  routeInfoWindow = new kakao.maps.InfoWindow({
    position: originPosition,
    content: `
      <div style="padding:12px;padding-bottom:16px;max-width:250px;min-width:220px;font-size:13px;text-align:center;background:white;color:#1f2937;border-radius:8px;box-shadow:0 2px 8px rgba(0,0,0,0.15);overflow:hidden;">
        <div style="margin-bottom:8px;">
          <strong style="color:#111827;font-size:14px;">${emoji} ${placeName}까지</strong>
        </div>
        <div style="margin-bottom:8px;line-height:1.4;">
          <span style="color:#6b7280;font-size:12px;display:block;">직선 거리: ${distance.toFixed(2)}km</span>
          <span style="color:#6b7280;font-size:12px;display:block;">예상 시간: 약 ${timeMinutes}분</span>
        </div>
        <div style="margin-bottom:10px;">
          <small style="color:#9ca3af;font-size:10px;line-height:1.3;">* 실제 이동 거리와 시간은 더 길 수 있습니다</small>
        </div>
        <button onclick="openKakaoMapRoute(${destinationPosition.getLat()}, ${destinationPosition.getLng()}, '${placeName}')" 
                style="width:100%;padding:6px 12px;background:#9B59B6;color:white;border:none;border-radius:6px;cursor:pointer;font-size:11px;transition:background 0.2s;">
          📱 카카오맵에서 정확한 경로 보기
        </button>
      </div>
    `
  })
  routeInfoWindow.open(map, startMarker)
}

// 대중교통 경로
const findPublicTransitRoute = (origin, destination, placeName) => {
  const originPosition = new kakao.maps.LatLng(origin.lat, origin.lng)
  const destinationPosition = new kakao.maps.LatLng(destination.lat, destination.lng)
  
  const straightLine = [originPosition, destinationPosition]
  polyline = new kakao.maps.Polyline({
    path: straightLine,
    strokeWeight: 5,
    strokeColor: '#9B59B6',
    strokeOpacity: 0.7,
    strokeStyle: 'solid'
  })
  polyline.setMap(map)
  
  const bounds = new kakao.maps.LatLngBounds()
  bounds.extend(originPosition)
  bounds.extend(destinationPosition)
  map.setBounds(bounds)
  
  const distance = getDistance(origin.lat, origin.lng, destination.lat, destination.lng)
  const transitSpeed = 40
  const timeHours = distance / transitSpeed
  let timeMinutes = Math.ceil(timeHours * 60)
  
  const transferWaitingTime = Math.floor(distance / 2) * 5
  timeMinutes += transferWaitingTime + 5
  
  routeInfoWindow = new kakao.maps.InfoWindow({
    position: originPosition,
    content: `
      <div style="padding:12px;padding-bottom:16px;max-width:260px;min-width:220px;font-size:13px;text-align:center;background:white;color:#1f2937;border-radius:8px;box-shadow:0 2px 8px rgba(0,0,0,0.15);overflow:hidden;">
        <div style="margin-bottom:8px;">
          <strong style="color:#111827;font-size:14px;">🚆 ${placeName}까지</strong>
        </div>
        <div style="margin-bottom:8px;line-height:1.4;">
          <span style="color:#6b7280;font-size:12px;display:block;">직선 거리: ${distance.toFixed(2)}km</span>
          <span style="color:#6b7280;font-size:12px;display:block;">예상 시간: 약 ${timeMinutes}분</span>
        </div>
        <div style="margin-bottom:10px;">
          <small style="color:#9ca3af;font-size:10px;line-height:1.3;">* 실제 이동 시간은 환승 및 대기 시간에 따라 다를 수 있습니다</small>
        </div>
        <button onclick="openKakaoMapRoute(${destination.lat}, ${destination.lng}, '${placeName}')" 
                style="width:100%;padding:6px 12px;background:#9B59B6;color:white;border:none;border-radius:6px;cursor:pointer;font-size:11px;transition:background 0.2s;">
          📱 카카오맵에서 정확한 경로 보기
        </button>
      </div>
    `
  })
  routeInfoWindow.open(map, startMarker)
}

// 거리 계산 함수
const getDistance = (lat1, lon1, lat2, lon2) => {
  const R = 6371
  const dLat = deg2rad(lat2 - lat1)
  const dLon = deg2rad(lon2 - lon1)
  const a = Math.sin(dLat/2) * Math.sin(dLat/2) +
            Math.cos(deg2rad(lat1)) * Math.cos(deg2rad(lat2)) * 
            Math.sin(dLon/2) * Math.sin(dLon/2)
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a))
  return R * c
}

const deg2rad = (deg) => {
  return deg * (Math.PI/180)
}

// 카카오맵 스크립트 로드
const loadKakaoMapScript = () => {
  return new Promise((resolve, reject) => {
    // API 키 검증
    if (!KAKAO_MAP_API_KEY) {
      console.error('카카오맵 API 키가 없습니다. .env 파일을 확인해주세요.')
      reject(new Error('카카오맵 API 키가 설정되지 않았습니다.'))
      return
    }

    console.log('카카오맵 API 키:', KAKAO_MAP_API_KEY ? '설정됨' : '설정되지 않음')

    // 이미 카카오맵이 로드되었는지 확인
    if (window.kakao && window.kakao.maps && window.kakao.maps.LatLng) {
      console.log('카카오맵이 이미 완전히 로드되어 있습니다.')
      initMapDirectly()
      setupGlobalFunctions()
      resolve()
      return
    }

    // 기존 스크립트 제거 (재로드를 위해)
    const existingScripts = document.querySelectorAll('script[src*="dapi.kakao.com"]')
    existingScripts.forEach(script => {
      console.log('기존 카카오맵 스크립트 제거')
      script.remove()
    })

    console.log('카카오맵 스크립트를 새로 로드합니다.')
    
    const script = document.createElement('script')
    const protocol = window.location.protocol === 'https:' ? 'https:' : 'http:'
    script.src = `${protocol}//dapi.kakao.com/v2/maps/sdk.js?appkey=${KAKAO_MAP_API_KEY}&libraries=services&autoload=false`
    script.type = 'text/javascript'
    script.async = false
    script.defer = false
    
    console.log('스크립트 URL:', script.src)
    
    // 타임아웃 설정 (30초)
    const timeout = setTimeout(() => {
      console.error('카카오맵 스크립트 로드 타임아웃')
      script.remove()
      reject(new Error('카카오맵 스크립트 로드 타임아웃'))
    }, 30000)
    
    script.onload = () => {
      clearTimeout(timeout)
      console.log('카카오맵 스크립트 로드 완료')
      
      // kakao.maps.load를 사용하여 완전한 초기화
      if (window.kakao && window.kakao.maps) {
        window.kakao.maps.load(() => {
          console.log('카카오맵 API 초기화 완료')
          initMapDirectly()
          setupGlobalFunctions()
          resolve()
        })
      } else {
        console.error('카카오맵 스크립트는 로드되었지만 kakao 객체가 없습니다.')
        reject(new Error('카카오맵 API 로드 실패'))
      }
    }
    
    script.onerror = (error) => {
      clearTimeout(timeout)
      console.error('카카오맵 스크립트 로드 실패:', error)
      console.error('스크립트 URL:', script.src)
      console.error('현재 도메인:', window.location.origin)
      console.error('가능한 원인:')
      console.error('1. 네트워크 연결 문제')
      console.error('2. API 키가 유효하지 않음')
      console.error('3. 도메인이 등록되지 않음 - 카카오 개발자 콘솔에서 다음 도메인들을 등록해주세요:')
      console.error(`   - ${window.location.origin}`)
      console.error('   - http://localhost:5173')
      console.error('   - https://localhost:5173')
      console.error('4. HTTPS 환경에서 HTTP 리소스 로드 시도 (Mixed Content)')
      console.error('5. 카카오 서버 문제')
      
      script.remove()
      reject(new Error('카카오맵 스크립트 로드 실패'))
    }
    
    // head에 추가 (공식 가이드 권장)
    document.head.appendChild(script)
  })
}

// 지도 초기화 (kakao.maps.load 콜백에서 호출)
const initMapDirectly = () => {
  console.log('지도 초기화 시작...')
  
  const container = mapContainer.value
  if (!container) {
    console.error('지도 컨테이너를 찾을 수 없습니다.')
    return
  }

  try {
    const options = {
      center: new kakao.maps.LatLng(37.49818, 127.027386), // 기본 위치
      level: 3
    }
    
    map = new kakao.maps.Map(container, options)
    infowindow = new kakao.maps.InfoWindow({ zIndex: 1 })
    
    // 지도 클릭 이벤트 리스너 추가
    kakao.maps.event.addListener(map, 'click', (mouseEvent) => {
      if (mapClickMode) {
        const latlng = mouseEvent.latLng
        const lat = latlng.getLat()
        const lng = latlng.getLng()
        setLocationByClick(lat, lng)
      }
    })
    
    console.log('지도 초기화 완료')
    
    // 현재 위치 자동 가져오기 (더 빠르게)
    setTimeout(() => {
      console.log('자동 위치 검색 시작')
      getCurrentLocation()
    }, 500)
  } catch (error) {
    console.error('지도 생성 중 오류 발생:', error)
  }
}

// 전역 함수 설정
const setupGlobalFunctions = () => {
  window.findRoute = findRoute
  
  // 위치 새로고침 함수
  window.refreshCurrentLocation = () => {
    console.log('위치 새로고침 요청됨')
    getCurrentLocation()
  }
  
  // 수동 위치 입력 함수
  window.showManualLocationInput = () => {
    console.log('수동 위치 입력 요청됨')
    showManualLocationInput()
  }
  
  // 새로운 통합 카카오맵 경로 함수
  window.openKakaoMapRoute = (lat, lng, placeName) => {
    if (!currentPosition) {
      showWarning('현재 위치를 먼저 설정해주세요.')
      getCurrentLocation()
      return
    }
    
    // 웹 카카오맵 URL 생성
    const webUrl = `https://map.kakao.com/link/to/${encodeURIComponent(placeName)},${lat},${lng}/from/${encodeURIComponent(currentPosition.manual ? '설정위치' : '현재위치')},${currentPosition.lat},${currentPosition.lng}`
    
    // 새 탭에서 카카오맵 열기
    window.open(webUrl, '_blank')
  }
  
  // 기존 대중교통 함수는 호환성을 위해 유지
  window.openKakaoMapForTransit = (lat, lng, placeName) => {
    window.openKakaoMapRoute(lat, lng, placeName)
  }
}

// 컴포넌트 마운트
onMounted(async () => {
  console.log('BankSearchView 컴포넌트 마운트 시작')
  console.log('현재 URL:', window.location.href)
  
  if (!KAKAO_MAP_API_KEY) {
    console.error('카카오맵 API 키가 설정되지 않았습니다!')
    showError('카카오맵 API 키가 설정되지 않았습니다. .env 파일을 확인해주세요.')
    return
  }
  
  // 네트워크 연결 확인
  if (!navigator.onLine) {
    console.error('네트워크가 연결되지 않았습니다.')
    showError('네트워크 연결을 확인해주세요.')
    return
  }
  
  try {
    console.log('카카오맵 스크립트 로드 시작...')
    await loadKakaoMapScript()
    console.log('카카오맵 스크립트 로드 완료, 지도는 콜백에서 초기화됩니다.')
    console.log('은행 검색 페이지 초기화 완료')
  } catch (error) {
    console.error('카카오맵 초기화 실패:', error)
    console.error('에러 상세:', error.message)
    
    // 사용자에게 더 구체적인 안내 제공
    let errorMessage = '카카오맵을 로드할 수 없습니다.'
    let suggestions = []
    
    if (error.message.includes('API 키')) {
      errorMessage = 'API 키 설정 문제입니다.'
      suggestions.push('• 카카오 개발자 콘솔에서 API 키를 확인해주세요.')
      suggestions.push('• 도메인이 올바르게 등록되었는지 확인해주세요.')
    } else if (error.message.includes('스크립트') || error.message.includes('타임아웃')) {
      errorMessage = '카카오맵 서버 연결에 실패했습니다.'
      suggestions.push('• 네트워크 연결을 확인해주세요.')
      suggestions.push('• 방화벽이나 광고 차단기를 확인해주세요.')
      suggestions.push('• 잠시 후 다시 시도해주세요.')
    }
    
    console.log('해결 방법:')
    suggestions.forEach(suggestion => console.log(suggestion))
    
    showError(`${errorMessage}\n\n${suggestions.join('\n')}\n\n개발자 도구 콘솔에서 자세한 오류를 확인할 수 있습니다.`)
  }
})

// 시도 변경 감지
watch(selectedSido, () => {
  selectedSigungu.value = ''
})

// 컴포넌트 정리 (언마운트 시)
onUnmounted(() => {
  console.log('BankSearchView 컴포넌트 언마운트')
  stopLocationTracking()
  
  // 정보창 정리
  if (currentLocationInfoWindow) {
    currentLocationInfoWindow.close()
    currentLocationInfoWindow = null
  }
  
  // 마커 정리
  if (window.currentLocationMarker) {
    window.currentLocationMarker.setMap(null)
    window.currentLocationMarker = null
  }
})
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600&display=swap');

.bank-search-container {
  font-family: 'Be Vietnam Pro', sans-serif;
  background-color: #f8fafc;
  max-width: 1400px;
  margin: 0 auto;
  border-radius: 15px;
  min-height: 100vh;
  padding: 80px;
}

.header {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 24px 24px 24px;
}

.back-link {
  color: #4b5563;
  font-size: 0.95rem;
  cursor: pointer;
  margin-bottom: 16px;
  display: inline-block;
  transition: color 0.2s ease;
}
.back-link:hover {
  color: #111827;
}

.header h1 {
  font-size: 2.25rem;
  font-weight: 600;
  color: #111827;
  margin: 0 0 8px 0;
}

.header p {
  font-size: 1.1rem;
  color: #6b7280;
  margin: 0;
}

.main-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 24px;
  display: flex;
  gap: 24px;
  height: calc(100vh - 200px);
}

.sidebar {
  width: 320px;
  background-color: #ffffff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.04);
  overflow-y: auto;
  flex-shrink: 0;
}

.search-section h3,
.route-section h3 {
  font-size: 1.125rem;
  font-weight: 600;
  color: #111827;
  margin: 0 0 16px 0;
}

.form-group {
  margin-bottom: 16px;
}

.form-group label {
  display: block;
  font-size: 0.875rem;
  font-weight: 500;
  color: #374151;
  margin-bottom: 6px;
}

.form-select {
  width: 100%;
  padding: 10px 12px;
  font-size: 0.875rem;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  background-color: #ffffff;
  color: #1f2937;
  outline: none;
  transition: border-color 0.2s ease;
}

.form-select:focus {
  border-color: #3b82f6;
}

.search-btn, .location-btn {
  width: 100%;
  padding: 12px 16px;
  background-color: #3b82f6;
  color: #ffffff;
  border: none;
  border-radius: 8px;
  font-size: 0.875rem;
  font-weight: 500;
  cursor: pointer;
  transition: background-color 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  margin-bottom: 12px;
}

.search-btn:hover, .location-btn:hover {
  background-color: #2563eb;
}

.search-btn:disabled {
  background-color: #9ca3af;
  cursor: not-allowed;
}

.location-btn {
  background-color: #059669;
}

.location-btn:hover {
  background-color: #047857;
}

.manual-location-btn {
  width: 100%;
  padding: 12px 16px;
  background-color: #7c3aed;
  color: #ffffff;
  border: none;
  border-radius: 8px;
  font-size: 0.875rem;
  font-weight: 500;
  cursor: pointer;
  transition: background-color 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  margin-bottom: 12px;
}

.manual-location-btn:hover {
  background-color: #6d28d9;
}

.manual-location-btn svg {
  width: 18px;
  height: 18px;
}

.search-btn svg, .location-btn svg {
  width: 18px;
  height: 18px;
}

.divider {
  height: 1px;
  background-color: #e5e7eb;
  margin: 24px 0;
}

.help-text {
  font-size: 0.75rem;
  color: #6b7280;
  margin-top: 4px;
}

.info-section {
  margin-bottom: 24px;
}

.info-section h3 {
  font-size: 0.95rem;
  font-weight: 600;
  color: #374151;
  margin-bottom: 12px;
}

.info-content {
  background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
  border-radius: 8px;
  padding: 12px;
  border-left: 3px solid #0ea5e9;
}

.tip-list {
  margin: 0;
  padding-left: 16px;
  list-style: none;
}

.tip-list li {
  font-size: 0.8rem;
  color: #1e40af;
  margin-bottom: 6px;
  position: relative;
}

.tip-list li:before {
  content: '✓';
  color: #059669;
  font-weight: bold;
  position: absolute;
  left: -16px;
}

.tip-list li:last-child {
  margin-bottom: 0;
}

.map-container {
  flex: 1;
  position: relative;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.04);
}

#map {
  width: 100%;
  height: 100%;
}

.loading-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(255, 255, 255, 0.9);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #e5e7eb;
  border-top: 4px solid #3b82f6;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 12px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.loading-overlay p {
  color: #6b7280;
  font-size: 0.875rem;
  margin: 0;
}

/* 반응형 처리 */
@media (max-width: 1024px) {
  .main-content {
    flex-direction: column;
    height: auto;
  }

  .sidebar {
    width: 100%;
    margin-bottom: 24px;
  }

  .map-container {
    height: 500px;
  }
}

@media (max-width: 768px) {
  .bank-search-container {
    padding-top: 60px;
  }

  .header {
    padding: 0 16px 16px 16px;
  }

  .header h1 {
    font-size: 1.75rem;
  }

  .header p {
    font-size: 1rem;
  }

  .main-content {
    padding: 0 16px;
  }

  .sidebar {
    padding: 20px;
  }

  .map-container {
    height: 400px;
  }
}
</style> 