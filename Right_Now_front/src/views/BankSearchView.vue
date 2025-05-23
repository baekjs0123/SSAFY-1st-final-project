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
            <label for="bank">은행 선택</label>
            <select id="bank" v-model="selectedBank" class="form-select">
              <option value="">은행 선택</option>
              <option v-for="bank in bankInfo" :key="bank" :value="bank">
                {{ bank }}
              </option>
            </select>
          </div>

          <!-- 검색 버튼 -->
          <button @click="searchBanks" class="search-btn" :disabled="loading">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" d="m21 21-5.197-5.197m0 0A7.5 7.5 0 1 0 5.196 5.196a7.5 7.5 0 0 0 10.607 10.607Z" />
            </svg>
            {{ loading ? '검색 중...' : '검색' }}
          </button>

          <!-- 현재 위치 버튼 -->
          <button @click="getCurrentLocation" class="location-btn">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" d="M15 10.5a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z" />
              <path stroke-linecap="round" stroke-linejoin="round" d="M19.5 10.5c0 7.142-7.5 11.25-7.5 11.25S4.5 17.642 4.5 10.5a7.5 7.5 0 1 1 15 0Z" />
            </svg>
            현재 위치로 이동
          </button>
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
import { ref, onMounted, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { mapInfo, bankInfo } from '../data/mapData.js'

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

// 현재 위치 가져오기
const getCurrentLocation = () => {
  if (navigator.geolocation) {
    navigator.geolocation.getCurrentPosition(
      (position) => {
        const lat = position.coords.latitude
        const lng = position.coords.longitude
        currentPosition = { lat, lng }
        
        // 지도 중심을 현재 위치로 이동
        const moveLatLon = new kakao.maps.LatLng(lat, lng)
        map.setCenter(moveLatLon)
        
        // 현재 위치 마커 표시
        const currentMarker = new kakao.maps.Marker({
          position: moveLatLon,
          map: map,
          title: '현재 위치'
        })
        
        const iwContent = `
          <div style="padding:10px;text-align:center;">
            <strong>현재 위치</strong><br>
            <small>위도: ${lat.toFixed(6)}</small><br>
            <small>경도: ${lng.toFixed(6)}</small>
          </div>
        `
        
        const currentInfoWindow = new kakao.maps.InfoWindow({
          content: iwContent
        })
        
        kakao.maps.event.addListener(currentMarker, 'click', () => {
          currentInfoWindow.open(map, currentMarker)
        })
      },
      (error) => {
        console.error('현재 위치를 가져올 수 없습니다:', error)
        alert('현재 위치를 가져올 수 없습니다. 위치 권한을 확인해주세요.')
      }
    )
  } else {
    alert('이 브라우저에서는 위치 서비스를 지원하지 않습니다.')
  }
}

// 은행 검색
const searchBanks = async () => {
  const queryParts = []
  if (selectedSido.value) queryParts.push(selectedSido.value)
  if (selectedSigungu.value) queryParts.push(selectedSigungu.value)
  if (selectedBank.value) queryParts.push(selectedBank.value)

  const query = queryParts.join(' ')
  if (!query) {
    alert('검색할 지역이나 키워드를 입력하세요.')
    return
  }

  loading.value = true
  
  try {
    // services 라이브러리가 필요한 시점에 로드
    await loadServicesLibrary()
    
    const ps = new kakao.maps.services.Places()
    ps.keywordSearch(query, (data, status) => {
      loading.value = false
      
      if (status === kakao.maps.services.Status.OK) {
        // 기존 마커 제거
        markers.forEach(marker => marker.setMap(null))
        markers = []

        const bounds = new kakao.maps.LatLngBounds()

        data.forEach(place => {
          const position = new kakao.maps.LatLng(place.y, place.x)
          
          // 선택된 시군구가 있다면 해당 지역만 필터링
          if (!selectedSigungu.value || place.address_name.includes(selectedSigungu.value)) {
            const marker = new kakao.maps.Marker({
              map: map,
              position: position
            })
            markers.push(marker)

            // 마커 클릭 이벤트
            kakao.maps.event.addListener(marker, 'click', () => {
              const iwContent = `
                <div style="padding:15px;width:280px;font-size:13px;">
                  <strong style="font-size:14px;">${place.place_name}</strong><br>
                  <p style="margin:8px 0;color:#666;">${place.address_name}</p>
                  ${place.phone ? `<p style="margin:4px 0;color:#666;">📞 ${place.phone}</p>` : ''}
                  <button onclick="findRoute(${place.y}, ${place.x}, '${place.place_name}')" 
                          style="width:100%;padding:8px;background:#3b82f6;color:white;
                                border:none;border-radius:6px;cursor:pointer;margin-top:8px;font-weight:500;">
                    길찾기
                  </button>
                </div>
              `
              
              infowindow.setContent(iwContent)
              infowindow.open(map, marker)
            })

            bounds.extend(position)
          }
        })

        if (markers.length > 0) {
          map.setBounds(bounds)
        } else {
          alert('해당 지역에서 검색 결과를 찾을 수 없습니다.')
        }
      } else {
        alert('검색 결과가 없습니다.')
      }
    })
  } catch (error) {
    loading.value = false
    console.error('은행 검색 중 오류 발생:', error)
    alert('은행 검색 중 오류가 발생했습니다. 다시 시도해주세요.')
  }
}

// 경로 찾기 함수
const findRoute = (destLat, destLng, placeName) => {
  if (!currentPosition) {
    alert('먼저 현재 위치를 설정해주세요.')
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
        <div style="padding:12px;font-size:13px;text-align:center;min-width:200px;">
          <strong>🚗 ${placeName}까지</strong><br>
          거리: ${(distance / 1000).toFixed(1)}km<br>
          예상 시간: ${Math.floor(duration / 60)}분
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
      <div style="padding:12px;font-size:13px;text-align:center;min-width:200px;">
        <strong>${emoji} ${placeName}까지</strong><br>
        직선 거리: ${distance.toFixed(2)}km<br>
        예상 시간: 약 ${timeMinutes}분<br>
        <small style="color:#666;">* 실제 이동 거리와 시간은 더 길 수 있습니다</small>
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
      <div style="padding:12px;font-size:13px;text-align:center;min-width:220px;">
        <strong>🚆 ${placeName}까지</strong><br>
        직선 거리: ${distance.toFixed(2)}km<br>
        예상 시간: 약 ${timeMinutes}분<br>
        <small style="color:#666;">* 실제 이동 시간은 환승 및 대기 시간에 따라 다를 수 있습니다</small><br>
        <button onclick="openKakaoMapForTransit(${destination.lat}, ${destination.lng}, '${placeName}')" 
                style="margin-top:8px;padding:6px 12px;background:#9B59B6;color:white;border:none;border-radius:4px;cursor:pointer;width:100%;font-size:12px;">
          카카오맵에서 정확한 경로 보기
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

// services 라이브러리 동적 로드
const loadServicesLibrary = () => {
  return new Promise((resolve, reject) => {
    // 이미 services가 로드되었는지 확인
    if (window.kakao.maps.services) {
      console.log('services 라이브러리가 이미 로드되어 있습니다.')
      resolve()
      return
    }

    console.log('services 라이브러리를 동적으로 로드합니다.')
    
    const script = document.createElement('script')
    const protocol = window.location.protocol === 'https:' ? 'https:' : 'http:'
    script.src = `${protocol}//dapi.kakao.com/v2/maps/sdk.js?appkey=${KAKAO_MAP_API_KEY}&libraries=services&autoload=false`
    script.type = 'text/javascript'
    
    script.onload = () => {
      console.log('services 라이브러리 로드 완료')
      resolve()
    }
    
    script.onerror = (error) => {
      console.error('services 라이브러리 로드 실패:', error)
      reject(new Error('services 라이브러리 로드 실패'))
    }
    
    document.head.appendChild(script)
  })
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
    console.log('현재 프로토콜:', window.location.protocol)

    // 이미 카카오맵이 로드되었는지 확인
    if (window.kakao && window.kakao.maps) {
      console.log('카카오맵이 이미 로드되어 있습니다.')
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
    // 현재 페이지 프로토콜에 맞춰 스크립트 URL 설정 (일단 services 라이브러리 제외)
    const protocol = window.location.protocol === 'https:' ? 'https:' : 'http:'
    script.src = `${protocol}//dapi.kakao.com/v2/maps/sdk.js?appkey=${KAKAO_MAP_API_KEY}`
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
      
      // 카카오맵 API가 완전히 로드될 때까지 대기
      if (window.kakao && window.kakao.maps) {
        // kakao.maps.load() 콜백을 사용하여 완전한 초기화 보장
        window.kakao.maps.load(() => {
          console.log('카카오맵 API 초기화 완료')
          // LatLng 생성자가 준비될 때까지 대기
          const checkAndInit = () => {
            if (window.kakao.maps.LatLng && typeof window.kakao.maps.LatLng === 'function') {
              console.log('LatLng 생성자 준비 완료')
              initMapDirectly()
              setupGlobalFunctions()
              resolve()
            } else {
              console.log('LatLng 생성자 대기 중...')
              setTimeout(checkAndInit, 100) // 100ms 후 재시도
            }
          }
          checkAndInit()
        })
      } else {
        // 약간의 지연 후 다시 확인
        setTimeout(() => {
          if (window.kakao && window.kakao.maps) {
            window.kakao.maps.load(() => {
              console.log('카카오맵 API 지연 초기화 완료')
              // LatLng 생성자가 준비될 때까지 대기
              const checkAndInit = () => {
                if (window.kakao.maps.LatLng && typeof window.kakao.maps.LatLng === 'function') {
                  console.log('LatLng 생성자 지연 준비 완료')
                  initMapDirectly()
                  setupGlobalFunctions()
                  resolve()
                } else {
                  console.log('LatLng 생성자 지연 대기 중...')
                  setTimeout(checkAndInit, 100) // 100ms 후 재시도
                }
              }
              checkAndInit()
            })
          } else {
            console.error('카카오맵 스크립트는 로드되었지만 kakao 객체가 없습니다.')
            reject(new Error('카카오맵 API 로드 실패'))
          }
        }, 1000)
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
    
    console.log('지도 초기화 완료')
    
    // 현재 위치 자동 가져오기
    setTimeout(() => {
      getCurrentLocation()
    }, 1000)
  } catch (error) {
    console.error('지도 생성 중 오류 발생:', error)
  }
}

// 전역 함수 설정
const setupGlobalFunctions = () => {
  window.findRoute = findRoute
  window.openKakaoMapForTransit = (lat, lng, placeName) => {
    if (!currentPosition) {
      alert('현재 위치를 먼저 설정해주세요.')
      return
    }
    
    const url = `kakaomap://route?sp=${currentPosition.lat},${currentPosition.lng}&ep=${lat},${lng}&by=PUBLICTRANSIT`
    
    if (confirm('대중교통 경로는 카카오맵 앱에서 확인할 수 있습니다. 앱으로 이동하시겠습니까?')) {
      window.location.href = url
      
      setTimeout(() => {
        const webUrl = `https://map.kakao.com/link/to/${encodeURIComponent(placeName)},${lat},${lng}/from/${encodeURIComponent('현재위치')},${currentPosition.lat},${currentPosition.lng}`
        window.open(webUrl, '_blank')
      }, 3000)
    }
  }
}

// 컴포넌트 마운트
onMounted(async () => {
  console.log('BankSearchView 컴포넌트 마운트 시작')
  console.log('현재 URL:', window.location.href)
  console.log('User Agent:', navigator.userAgent)
  console.log('환경변수 확인:')
  console.log('- VITE_KAKAO_MAP_API_KEY:', KAKAO_MAP_API_KEY ? `설정됨 (${KAKAO_MAP_API_KEY.substring(0, 10)}...)` : '설정되지 않음')
  console.log('- VITE_KAKAO_REST_API_KEY:', KAKAO_REST_API_KEY ? `설정됨 (${KAKAO_REST_API_KEY.substring(0, 10)}...)` : '설정되지 않음')
  
  if (!KAKAO_MAP_API_KEY) {
    console.error('카카오맵 API 키가 설정되지 않았습니다!')
    alert('카카오맵 API 키가 설정되지 않았습니다. .env 파일을 확인해주세요.')
    return
  }
  
  // 네트워크 연결 확인
  if (!navigator.onLine) {
    console.error('네트워크가 연결되지 않았습니다.')
    alert('네트워크 연결을 확인해주세요.')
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
    
    alert(`${errorMessage}\n\n${suggestions.join('\n')}\n\n개발자 도구 콘솔에서 자세한 오류를 확인할 수 있습니다.`)
  }
})

// 시도 변경 감지
watch(selectedSido, () => {
  selectedSigungu.value = ''
})
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600&display=swap');

.bank-search-container {
  font-family: 'Be Vietnam Pro', sans-serif;
  background-color: #f8fafc;
  min-height: 100vh;
  padding-top: 80px;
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