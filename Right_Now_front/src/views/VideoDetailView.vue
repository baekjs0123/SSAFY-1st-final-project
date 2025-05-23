<template>
  <div class="container">
    <!-- 뒤로가기 -->
    <div class="back-link mb-3" @click="goBack">← 뒤로가기</div>
    
    <!-- 로딩 중 -->
    <div v-if="loading" class="loading-state">
      <p>영상 정보를 불러오는 중입니다...</p>
    </div>
    
    <!-- 에러 발생 -->
    <div v-else-if="error" class="error-state">
      <p>{{ error }}</p>
    </div>
    
    <!-- video 데이터 없음 -->
    <div v-else-if="!video" class="error-state">
      <p>영상 정보를 찾을 수 없습니다.</p>
    </div>
    
    <!-- 상세 정보 -->
    <div v-else class="video-detail">
      <!-- 제목 & 업로드 날짜 -->
      <div class="video-header">
        <h1 class="video-title">{{ video.snippet.title }}</h1>
        <p class="video-date">
          업로드: {{ formatDate(video.snippet.publishedAt) }}
        </p>
      </div>
      
      <!-- YouTube iframe -->
      <div class="video-player-container">
        <iframe 
          width="100%" 
          height="500" 
          :src="`https://www.youtube.com/embed/${videoId}`" 
          frameborder="0"
          allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" 
          allowfullscreen
        ></iframe>
      </div>
      
      <div class="video-actions">
        <!-- 채널 정보 -->
        <div class="channel-info">
          <img 
            v-if="channelThumbnails && channelThumbnails.default && channelThumbnails.default.url"
            :src="channelThumbnails.default.url"
            alt="채널 프로필"
            class="channel-avatar"
            width="40" 
            height="40"
            @error="onProfileImageError"
          >
          <div 
            v-else
            class="channel-placeholder"
          >
            {{ getInitial(video.snippet.channelTitle) }}
          </div>
          
          <div class="channel-details">
            <div class="channel-name">{{ video.snippet.channelTitle }}</div>
            <div v-if="channelStats" class="channel-stats">
              구독자 {{ formatNumber(channelStats.subscriberCount) }}명
            </div>
          </div>

          <!-- 채널 저장/취소 버튼 -->
          <button 
            v-if="isChannelSaved"
            @click="removeChannel"
            class="btn btn-outline"
          >
            채널 저장 취소
          </button>
          <button 
            v-else
            @click="saveChannel"
            class="btn btn-outline"
          >
            채널 저장
          </button>
        </div>

        <!-- 동영상 저장 버튼 -->
        <div class="video-save">
          <button 
            v-if="isVideoSaved" 
            @click="removeVideo" 
            class="btn btn-danger"
          >
            저장 취소
          </button>
          <button 
            v-else 
            @click="saveVideo" 
            class="btn btn-primary"
          >
            나중에 보기
          </button>
        </div>
      </div>

      <!-- 설명(Description) 부분 -->
      <div class="video-description">
        <h4>영상 설명</h4>
        <div class="description-content">
          <pre>{{ video.snippet.description }}</pre>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useYoutubeStore } from '../stores/youtubeStore'

const route        = useRoute()
const router       = useRouter()
const youtubeStore = useYoutubeStore()

// reactive state
const videoId      = computed(() => route.params.id)
const video        = ref(null)
const loading      = computed(() => youtubeStore.loading)
const error        = computed(() => youtubeStore.error)
const isVideoSaved = ref(false)
const gapiLoaded = ref(false)
const channelThumbnails = ref(null)
const channelStats = ref(null)
const defaultProfileImage = 'https://via.placeholder.com/40x40?text=Ch'

// 채널명 첫 글자 가져오기
function getInitial(title) {
  if (!title) return '?'
  return title.charAt(0).toUpperCase()
}

// 이미지 로드 오류 처리
function onProfileImageError(event) {
  console.log('채널 프로필 이미지 로드 실패')
  event.target.src = defaultProfileImage
}

// 숫자 포맷팅 (ex: 1000 -> 1,000)
function formatNumber(num) {
  if (!num) return 0
  return new Intl.NumberFormat('ko-KR').format(num)
}

// 날짜 포맷 함수
function formatDate(dateString) {
  return new Date(dateString).toLocaleDateString('ko-KR')
}

// 뒤로가기
function goBack() {
  router.back()
}

// GAPI 로드 및 초기화
const initGapi = async () => {
  try {
    // youtubeStore에서 GAPI 클라이언트 로드
    await youtubeStore.loadGapiClient()
    gapiLoaded.value = youtubeStore.gapiInitialized
    
    if (gapiLoaded.value) {
      console.log('GAPI 초기화 성공, 비디오 정보 로드 시작')
      await loadVideoData()
    }
  } catch (error) {
    console.error('GAPI 초기화 오류:', error)
    error.value = '구글 API 초기화 중 오류가 발생했습니다: ' + error.message
    // GAPI 초기화 실패 시에도 기존 방식으로 비디오 정보 로드
    loadVideoData()
  }
}

// 저장 여부 체크
function checkIfVideoSaved() {
  const saved = JSON.parse(localStorage.getItem('savedVideos') || '[]')
  isVideoSaved.value = saved.some(v => v.id.videoId === videoId.value)
  console.log(videoId.value)
  // console.log(v)
}

// 저장
function saveVideo() {
  const saved = JSON.parse(localStorage.getItem('savedVideos') || '[]')
  saved.push({
    id: { videoId: videoId.value },
    snippet: { ...video.value.snippet }
  })
  localStorage.setItem('savedVideos', JSON.stringify(saved))
  isVideoSaved.value = true
}

// 삭제
function removeVideo() {
  let saved = JSON.parse(localStorage.getItem('savedVideos') || '[]')
  saved = saved.filter(v => v.id.videoId !== videoId.value)
  localStorage.setItem('savedVideos', JSON.stringify(saved))
  isVideoSaved.value = false
}

// 채널 저장 & 삭제 로직
const isChannelSaved = ref(false)

// 비디오 정보에서 채널 ID 추출 함수
function getChannelIdFromVideo() {
  if (video.value && video.value.snippet && video.value.snippet.channelId) {
    console.log('비디오 정보에서 채널 ID 추출:', video.value.snippet.channelId)
    return video.value.snippet.channelId
  }
  // video ID만 있고 객체가 없는 경우엔 null 반환
  return null
}

// 현재 URL에서 videoId와 관련된 채널 ID 가져오기 (API 호출 필요)
async function getChannelIdFromAPI() {
  if (!videoId.value) return null;
  
  try {
    console.log('API에서 채널 ID 가져오기 시도 (videoId):', videoId.value)
    
    // GAPI 사용 시도
    if (window.gapi && youtubeStore.gapiInitialized) {
      try {
        console.log('GAPI를 사용하여 비디오 정보 요청')
        const response = await window.gapi.client.youtube.videos.list({
          part: 'snippet',
          id: videoId.value
        });
        
        if (response && response.result && response.result.items && response.result.items.length > 0) {
          const channelId = response.result.items[0].snippet.channelId;
          console.log('GAPI로 채널 ID 획득 성공:', channelId);
          return channelId;
        }
      } catch (gapiError) {
        console.warn('GAPI 방식 비디오 정보 요청 실패, fetch 방식으로 전환:', gapiError);
      }
    }
    
    // 이미 API 호출이 되어있고 videoDetail이 있는지 확인
    if (youtubeStore.videoDetail && youtubeStore.videoDetail.snippet) {
      return youtubeStore.videoDetail.snippet.channelId
    }
    
    // API 호출로 비디오 정보 가져오기
    await youtubeStore.getVideoDetails(videoId.value)
    
    if (youtubeStore.videoDetail && youtubeStore.videoDetail.snippet) {
      return youtubeStore.videoDetail.snippet.channelId
    }
  } catch (error) {
    console.error('API에서 채널 ID 가져오기 실패:', error)
  }
  
  return null
}

// 채널 정보 (썸네일, 구독자 수 등) 가져오기
async function getChannelInfo() {
  try {
    const channelId = getChannelIdFromVideo();
    if (!channelId) {
      console.log('채널 ID를 찾을 수 없어 채널 정보를 가져올 수 없습니다.');
      return;
    }
    
    console.log('채널 정보 가져오기 시도:', channelId);
    
    // GAPI 사용 시도
    if (window.gapi && youtubeStore.gapiInitialized) {
      try {
        const response = await window.gapi.client.youtube.channels.list({
          part: 'snippet,statistics',
          id: channelId
        });
        
        if (response && response.result && response.result.items && response.result.items.length > 0) {
          const channelData = response.result.items[0];
          console.log('GAPI로 채널 정보 로드 성공:', channelData.snippet.title);
          
          // 채널 썸네일 설정
          channelThumbnails.value = channelData.snippet.thumbnails;
          
          // 채널 통계 정보 설정
          channelStats.value = channelData.statistics;
          
          return;
        }
      } catch (gapiError) {
        console.warn('GAPI 방식 채널 정보 요청 실패:', gapiError);
      }
    }
    
    // GAPI 실패 시 fetch로 시도
    const response = await fetch(
      `https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics&id=${channelId}&key=${youtubeStore.API_KEY}`
    );
    
    if (!response.ok) {
      throw new Error(`채널 정보 요청 실패 (${response.status})`);
    }
    
    const data = await response.json();
    
    if (data.items && data.items.length > 0) {
      const channelData = data.items[0];
      
      // 채널 썸네일 설정
      channelThumbnails.value = channelData.snippet.thumbnails;
      
      // 채널 통계 정보 설정
      channelStats.value = channelData.statistics;
      
      console.log('fetch로 채널 정보 로드 성공:', channelData.snippet.title);
    } else {
      console.warn('채널 정보를 찾을 수 없습니다:', channelId);
    }
  } catch (error) {
    console.error('채널 정보 가져오기 오류:', error);
  }
}

function checkIfChannelSaved() {
  try {
    const channelId = getChannelIdFromVideo()
    
    if (!channelId) {
      console.log('비디오에서 채널 ID를 찾을 수 없음, 저장 상태 확인 불가')
      isChannelSaved.value = false
      return
    }
    
    console.log('현재 채널 ID:', channelId)
    
    // localStorage에서 저장된 채널 목록 가져오기
    const saved = JSON.parse(localStorage.getItem('favoriteChannels') || '[]')
    console.log('저장된 채널 수:', saved.length)
    
    // 현재 채널이 저장되어 있는지 확인
    const isSaved = saved.some(channel => channel.id === channelId)
    console.log('현재 채널 저장 여부:', isSaved)
    
    // 상태 업데이트
    isChannelSaved.value = isSaved
  } catch (error) {
    console.error('채널 저장 상태 확인 중 오류:', error)
    isChannelSaved.value = false
  }
}

async function saveChannel() {
  try {
    // 1. 비디오 객체에서 채널 ID 가져오기 시도
    let channelId = getChannelIdFromVideo()
    let channelTitle = video.value?.snippet?.channelTitle || '채널 이름 없음'
    let channelDescription = video.value?.snippet?.description || ''
    let publishedAt = video.value?.snippet?.publishedAt || new Date().toISOString()
    
    // 2. 비디오 객체에서 채널 ID를 찾을 수 없으면 API에서 가져오기 시도
    if (!channelId) {
      console.log('비디오 객체에서 채널 ID를 찾을 수 없음, API 호출 시도')
      channelId = await getChannelIdFromAPI()
      
      // API에서도 채널 ID를 가져올 수 없으면 저장 불가
      if (!channelId) {
        console.error('채널 ID를 가져올 수 없어 저장할 수 없습니다.')
        return
      }
      
      // API 응답에서 정보 업데이트
      if (youtubeStore.videoDetail && youtubeStore.videoDetail.snippet) {
        channelTitle = youtubeStore.videoDetail.snippet.channelTitle || channelTitle
        channelDescription = youtubeStore.videoDetail.snippet.description || channelDescription
        publishedAt = youtubeStore.videoDetail.snippet.publishedAt || publishedAt
      }
    }
    
    // 3. 이제 채널 ID가 있으므로 저장 진행
    const savedRaw = localStorage.getItem('favoriteChannels')
    const saved = savedRaw ? JSON.parse(savedRaw) : []
    
    // 디버깅 정보
    console.log('=== 채널 저장 시작 ===')
    console.log('저장 전 채널 수:', saved.length)
    console.log('저장할 채널 ID:', channelId)
    console.log('저장할 채널 제목:', channelTitle)
    
    // 이미 저장된 채널인지 확인
    const alreadyExists = saved.some(channel => channel.id === channelId)
    console.log('이미 저장된 채널?', alreadyExists)
    
    if (!alreadyExists) {
      // YouTube Data API 스펙에 따라 필요한 채널 정보 저장
      const newChannel = {
        id: channelId,
        title: channelTitle,
        description: channelDescription,
        publishedAt: publishedAt,
        savedAt: new Date().toISOString(), // 저장 시간 기록
        thumbnails: channelThumbnails.value, // 채널 썸네일 정보 저장
        statistics: channelStats.value // 구독자 수 등 통계 정보 저장
      }
      
      // 새 채널 추가
      saved.push(newChannel)
      
      // localStorage에 저장
      localStorage.setItem('favoriteChannels', JSON.stringify(saved))
      console.log('채널 저장 완료. 저장 후 채널 수:', saved.length)
      console.log('저장된 채널 목록:', saved.map(c => c.title).join(', '))
    } else {
      console.log('이미 저장된 채널입니다')
    }
    
    // 상태 업데이트
    isChannelSaved.value = true
    console.log('=== 채널 저장 완료 ===')
  } catch (error) {
    console.error('채널 저장 중 오류 발생:', error)
  }
}

async function removeChannel() {
  try {
    // 비디오 객체에서 채널 ID 가져오기 시도
    let channelId = getChannelIdFromVideo()
    
    // 비디오 객체에서 채널 ID를 찾을 수 없으면 API에서 가져오기 시도
    if (!channelId) {
      channelId = await getChannelIdFromAPI()
      
      // API에서도 채널 ID를 가져올 수 없으면 삭제 불가
      if (!channelId) {
        console.error('채널 ID를 가져올 수 없어 삭제할 수 없습니다.')
        return
      }
    }
    
    console.log('=== 채널 삭제 시작 ===')
    console.log('삭제할 채널 ID:', channelId)
    
    // localStorage에서 채널 목록 가져오기
    let saved = JSON.parse(localStorage.getItem('favoriteChannels') || '[]')
    console.log('삭제 전 채널 수:', saved.length)
    
    // 해당 채널 ID를 제외한 나머지만 필터링
    saved = saved.filter(c => c.id !== channelId)
    console.log('삭제 후 채널 수:', saved.length)
    
    // 수정된 목록을 localStorage에 저장
    localStorage.setItem('favoriteChannels', JSON.stringify(saved))
    
    // 상태 업데이트
    isChannelSaved.value = false
    console.log('=== 채널 삭제 완료 ===')
  } catch (error) {
    console.error('채널 삭제 중 오류 발생:', error)
  }
}

// 비디오 데이터 로드 함수
async function loadVideoData() {
  try {
    // GAPI 사용 시도
    if (window.gapi && youtubeStore.gapiInitialized) {
      try {
        console.log('GAPI를 사용하여 비디오 상세 정보 요청:', videoId.value)
        const response = await window.gapi.client.youtube.videos.list({
          part: 'snippet,contentDetails,statistics',
          id: videoId.value
        });
        
        if (response && response.result && response.result.items && response.result.items.length > 0) {
          console.log('GAPI로 비디오 정보 로드 성공')
          const videoData = response.result.items[0]
          video.value = {
            id: { videoId: videoData.id },
            snippet: { ...videoData.snippet }
          }
          
          // 채널 정보 가져오기
          await getChannelInfo();
          return
        } else {
          console.warn('GAPI로 요청했으나 비디오 정보 없음, 다른 방식 시도')
        }
      } catch (gapiError) {
        console.warn('GAPI 방식 비디오 정보 요청 실패, 다른 방식 시도:', gapiError)
      }
    }
    
    // 1. 로컬 스토리지에서 검색 결과 확인 (최우선)
    const storedResults = localStorage.getItem('searchResults')
    if (storedResults) {
      const parsedResults = JSON.parse(storedResults)
      const foundVideo = parsedResults.find(v => v.id.videoId === videoId.value)
      
      if (foundVideo) {
        video.value = foundVideo
        await getChannelInfo();
        return
      }
    }
    
    // 2. decodedVideo 확인
    if (youtubeStore.decodedVideo && youtubeStore.decodedVideo.id.videoId === videoId.value) {
      video.value = youtubeStore.decodedVideo
      await getChannelInfo();
      return
    }
    
    // 3. searchResults에서 확인
    const found = youtubeStore.searchResults.find(v => v.id.videoId === videoId.value)
    if (found) {
      video.value = found
      await getChannelInfo();
      return
    }
    
    // 4. 저장된 비디오 목록에서 확인
    const savedVideos = JSON.parse(localStorage.getItem('savedVideos') || '[]')
    const savedVideo = savedVideos.find(v => v.id.videoId === videoId.value)
    if (savedVideo) {
      video.value = savedVideo
      await getChannelInfo();
      return
    }
    
    // 5. API로 상세 정보 요청
    await youtubeStore.getVideoDetails(videoId.value)
    if (youtubeStore.videoDetail) {
      video.value = {
        id: { videoId: youtubeStore.videoDetail.id },
        snippet: { ...youtubeStore.videoDetail.snippet }
      }
      await getChannelInfo();
    } else {
      console.error('비디오 정보를 찾을 수 없습니다')
    }
  } catch (err) {
    console.error('비디오 정보를 불러오는 중 오류가 발생했습니다:', err.message)
  }
}

// videoId 변경 감지
watch(videoId, () => {
  loadVideoData()
})

// video 객체 변경 감지
watch(video, (newVideo) => {
  if (newVideo) {
    console.log('비디오 정보 로드됨, 채널 저장 상태 확인')
    checkIfVideoSaved()
    checkIfChannelSaved()
    getChannelInfo()
  }
}, { deep: true })

// mounted: 데이터 로드 시작
onMounted(async () => {
  try {
    console.log('VideoDetail 컴포넌트 마운트됨')
    await initGapi() // GAPI 초기화 시도
    
    // 비디오 데이터가 로드되었는지 확인
    if (video.value) {
      console.log('비디오 데이터 로드 성공, 저장 상태 확인')
      checkIfVideoSaved()
      checkIfChannelSaved()
      getChannelInfo()
    } else {
      console.log('비디오 데이터 로드 실패, API 재시도')
      // API 추가 호출 시도
      const channelId = await getChannelIdFromAPI()
      if (channelId) {
        console.log('API에서 채널 ID 가져오기 성공:', channelId)
        const saved = JSON.parse(localStorage.getItem('favoriteChannels') || '[]')
        isChannelSaved.value = saved.some(channel => channel.id === channelId)
      }
    }
  } catch (error) {
    console.error('컴포넌트 마운트 중 오류:', error)
  }
})
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600&display=swap');

.container {
  padding: 32px 24px;
  max-width: 960px;
  margin: 32px auto;
  background-color: #ffffff;
  border-radius: 12px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.04);
  font-family: 'Be Vietnam Pro', sans-serif;
  color: #1f2937;
  min-height: 100vh;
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

.loading-state,
.error-state {
  text-align: center;
  padding: 40px 20px;
  font-size: 1rem;
  color: #6b7280;
}

.error-state {
  color: #ef4444;
}

.video-header {
  margin-bottom: 24px;
}

.video-title {
  font-size: 1.75rem;
  font-weight: 600;
  margin-bottom: 12px;
  color: #111827;
}

.video-date {
  color: #6b7280;
  font-size: 0.95rem;
  margin-bottom: 16px;
}

.video-player-container {
  position: relative;
  padding-bottom: 56.25%;
  height: 0;
  overflow: hidden;
  border-radius: 12px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
  margin-bottom: 24px;
}

.video-player-container iframe {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  border: none;
  border-radius: 12px;
}

.video-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.channel-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.channel-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  object-fit: cover;
}

.channel-placeholder {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background-color: #f3f4f6;
  display: flex;
  justify-content: center;
  align-items: center;
  font-size: 18px;
  font-weight: bold;
}

.channel-details {
  display: flex;
  flex-direction: column;
}

.channel-name {
  font-size: 1rem;
  font-weight: 600;
  margin-bottom: 2px;
  color: #1f2937;
}

.channel-stats {
  font-size: 0.85rem;
  color: #6b7280;
}

.btn {
  font-size: 0.9rem;
  padding: 6px 12px;
  border-radius: 8px;
  transition: all 0.2s ease;
}

.btn-outline {
  color: #6b7280;
  border: 1px solid #d1d5db;
  background-color: #ffffff;
}
.btn-outline:hover {
  background-color: #f3f4f6;
  color: #374151;
}

.btn-primary {
  background-color: #3b82f6;
  border: none;
  color: #ffffff;
}
.btn-primary:hover {
  background-color: #2563eb;
}

.btn-danger {
  background-color: #ef4444;
  border: none;
  color: #ffffff;
}
.btn-danger:hover {
  background-color: #dc2626;
}

.video-description {
  margin-top: 32px;
  padding: 20px;
  background-color: #f9fafb;
  border-radius: 12px;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.03);
}

.video-description h4 {
  font-size: 1.2rem;
  font-weight: 600;
  margin-bottom: 16px;
  color: #1f2937;
}

.description-content pre {
  white-space: pre-wrap;
  word-break: break-word;
  overflow-wrap: break-word;
  margin: 0;
  font-family: inherit;
  color: #374151;
  font-size: 0.95rem;
  line-height: 1.5;
}
</style>
