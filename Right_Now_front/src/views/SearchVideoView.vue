<template>
  <div class="container">
    <div class="back-link mb-3" @click="goBack">← 뒤로가기</div>
    
    <!-- 상단 헤더와 액션 버튼들 -->
    <div class="header-section">
      <div class="search-header">
        <h2>관심 종목 관련 영상 검색</h2>
        <div class="search-meta" v-if="hasSearched">
          총 <strong>{{ videos.length }}</strong>개의 영상을 찾았습니다.
        </div>
      </div>
      
      <!-- 액션 버튼들 -->
      <div class="action-buttons">
        <button class="action-btn" @click="goToLater">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" d="M5.25 5.653c0-.856.917-1.398 1.667-.986l11.54 6.347a1.125 1.125 0 0 1 0 1.972l-11.54 6.347a1.125 1.125 0 0 1-1.667-.986V5.653Z" />
          </svg>
          나중에 볼 동영상
        </button>
        <button class="action-btn" @click="goToFavorites">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" d="M17.593 3.322c1.1.128 1.907 1.077 1.907 2.185V21L12 17.25 4.5 21V5.507c0-1.108.806-2.057 1.907-2.185a48.507 48.507 0 0 1 11.186 0Z" />
          </svg>
          저장한 채널
        </button>
      </div>
    </div>

    <div class="search-bar">
      <input 
        type="text" 
        v-model="searchQuery" 
        placeholder="검색할 영상 제목을 입력하세요"
        @keyup.enter="searchVideos"
        ref="searchInput"
        class="search-input"
      />
      <button class="search-button" @click="searchVideos">검색</button>
    </div>
    
    <div v-if="loading" class="loading-state">
      <p>검색 중...</p>
    </div>
    
    <div v-else-if="error" class="error-state">
      <p>{{ error }}</p>
    </div>
    
    <div v-else-if="videos.length === 0 && hasSearched" class="no-results">
      <p>검색 결과가 없습니다.</p>
    </div>
    
    <div v-else-if="videos.length > 0" class="video-grid">
      <div 
        v-for="video in decodedVideos" 
        :key="video.id.videoId" 
        class="video-item"
        @click="goToVideoDetail(video)"
      >
        <div class="video-thumbnail">
          <img 
            :src="video.snippet.thumbnails.medium.url" 
            :alt="video.snippet.title" 
            @error="onThumbnailError"
          />
        </div>
        <div class="video-details">
          <div class="video-title">{{ video.snippet.title }}</div>
          <div class="video-meta">
            <div class="channel-name">{{ video.snippet.channelTitle }}</div>
            <div class="upload-date">{{ formatDate(video.snippet.publishedAt) }}</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick } from 'vue'
import { useYoutubeStore } from '../stores/youtubeStore'
import { useRouter } from 'vue-router'

const router = useRouter()
const youtubeStore = useYoutubeStore()
const searchQuery = ref('')
const hasSearched = ref(false)
const searchInput = ref(null)

// HTML 특수 문자 디코딩 함수
const decodeHtml = (html) => {
  if (!html) return '';
  const txt = document.createElement('textarea');
  txt.innerHTML = html;
  return txt.value;
}

// 날짜 포맷팅 함수
const formatDate = (dateString) => {
  const date = new Date(dateString)
  const now = new Date()
  const diffTime = now - date
  const diffDays = Math.floor(diffTime / (1000 * 60 * 60 * 24))
  
  if (diffDays === 0) {
    return '오늘'
  } else if (diffDays === 1) {
    return '1일 전'
  } else if (diffDays < 7) {
    return `${diffDays}일 전`
  } else if (diffDays < 30) {
    const weeks = Math.floor(diffDays / 7)
    return `${weeks}주 전`
  } else if (diffDays < 365) {
    const months = Math.floor(diffDays / 30)
    return `${months}개월 전`
  } else {
    const years = Math.floor(diffDays / 365)
    return `${years}년 전`
  }
}

// 썸네일 에러 처리 함수
const onThumbnailError = (event) => {
  event.target.src = 'https://via.placeholder.com/320x180/f3f4f6/9ca3af?text=No+Image'
}

// 컴퓨티드 속성을 사용하여 상태 관리
const videos = computed(() => youtubeStore.searchResults)
const loading = computed(() => youtubeStore.loading)
const error = computed(() => youtubeStore.error)

// 디코딩된 비디오 목록
const decodedVideos = computed(() => {
  return videos.value.map(video => {
    // 원본 객체를 변경하지 않기 위해 복사본 생성
    const decodedVideo = {
      ...video,
      snippet: {
        ...video.snippet,
        title: decodeHtml(video.snippet.title),
        description: decodeHtml(video.snippet.description),
        channelTitle: decodeHtml(video.snippet.channelTitle)
      }
    };
    return decodedVideo;
  });
});

const searchVideos = async () => {
  if (searchQuery.value.trim()) {
    hasSearched.value = true
    
    // 검색어 저장
    // localStorage.setItem('searchQuery', searchQuery.value)
    
    await youtubeStore.searchVideos(searchQuery.value)
  }
}

const goBack = () => {
  router.go(-1)
}

const goToVideoDetail = (video) => {
  // 디코딩된 비디오 데이터를 스토어에 저장
  youtubeStore.setDecodedVideo(video);
  router.push({ name: 'VideoDetail', params: { id: video.id.videoId } })
}

const goToLater = () => {
  router.push({ name: 'Later' })
}

const goToFavorites = () => {
  router.push({ name: 'FavoriteChannels' })
}

// 페이지가 마운트될 때 이전 상태 복원
onMounted(async () => {
  // 저장된 검색어 복원
  const savedQuery = localStorage.getItem('searchQuery')
  if (savedQuery) {
    searchQuery.value = savedQuery
  }
  
  // 저장된 검색 결과가 없거나 새로운 검색이 필요한 경우에만 API 호출
  const storedResults = localStorage.getItem('searchResults')
  if (storedResults) {
    try {
      const parsedResults = JSON.parse(storedResults)
      if (parsedResults.length > 0) {
        // 저장된 결과를 스토어에 설정
        youtubeStore.searchResults = parsedResults
        hasSearched.value = true
      }
    } catch (e) {
      console.error('저장된 검색 결과 파싱 오류:', e)
    }
  }
  
  // 검색 입력 필드에 포커스
  await nextTick()
  setTimeout(() => {
    searchInput.value?.focus()
  }, 300)

  // ✅ 검색 기록 제거 (다시 들어올 때 초기화)
  localStorage.removeItem('searchResults')
  localStorage.removeItem('searchQuery')

  // ✅ Pinia store도 초기화
  youtubeStore.searchResults = []
  hasSearched.value = false
  searchQuery.value = ''

  // ✅ 검색창 자동 포커스
  await nextTick()
  setTimeout(() => {
    searchInput.value?.focus()
  }, 300)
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

.header-section {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
  gap: 20px;
}

.search-header {
  flex: 1;
}

.search-header h2 {
  font-size: 1.75rem;
  font-weight: 600;
  color: #111827;
  margin: 0 0 6px 0;
}

.search-meta {
  font-size: 0.875rem;
  color: #6b7280;
}
.search-meta strong {
  color: #1f2937;
  font-weight: 500;
}

.search-bar {
  display: flex;
  gap: 12px;
  margin-bottom: 32px;
}

.search-input {
  flex: 1;
  padding: 12px 16px;
  font-size: 1rem;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  background-color: #ffffff;
  color: #1f2937;
  outline: none;
  transition: border-color 0.2s ease;
}

.search-input:focus {
  border-color: #3b82f6;
}

.search-input::placeholder {
  color: #9ca3af;
}

.search-button {
  padding: 12px 24px;
  background-color: #3b82f6;
  color: #ffffff;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 500;
  cursor: pointer;
  transition: background-color 0.2s ease;
}

.search-button:hover {
  background-color: #2563eb;
}

.loading-state,
.error-state,
.no-results {
  text-align: center;
  padding: 40px 20px;
  font-size: 1rem;
  color: #6b7280;
}

.error-state {
  color: #ef4444;
}

.video-grid {
  display: grid;
  gap: 16px;
}

.video-item {
  background-color: #f9fafb;
  border-radius: 12px;
  padding: 16px;
  display: flex;
  gap: 16px;
  transition: transform 0.2s ease, box-shadow 0.3s ease;
  cursor: pointer;
  box-shadow: 0 1px 6px rgba(0, 0, 0, 0.04);
}

.video-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.06);
}

.video-thumbnail {
  flex-shrink: 0;
  width: 180px;
  height: 101px;
  border-radius: 8px;
  overflow: hidden;
}

.video-thumbnail img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.video-details {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  min-height: 101px;
}

.video-title {
  font-size: 1rem;
  font-weight: 600;
  color: #1f2937;
  line-height: 1.4;
  margin-bottom: 8px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.video-meta {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.channel-name {
  font-size: 0.875rem;
  color: #6b7280;
  font-weight: 500;
}

.upload-date {
  font-size: 0.8rem;
  color: #9ca3af;
}

.action-buttons {
  display: flex;
  gap: 12px;
  flex-shrink: 0;
}

.action-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  background-color: #ffffff;
  color: #374151;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  font-size: 0.875rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
  white-space: nowrap;
}

.action-btn:hover {
  background-color: #f3f4f6;
  color: #1f2937;
  border-color: #9ca3af;
}

.action-btn svg {
  width: 18px;
  height: 18px;
}

/* 반응형 처리 */
@media (max-width: 768px) {
  .header-section {
    flex-direction: column;
    align-items: stretch;
    gap: 16px;
  }

  .action-buttons {
    justify-content: flex-end;
    flex-wrap: wrap;
  }

  .action-btn {
    font-size: 0.8rem;
    padding: 8px 12px;
  }

  .action-btn svg {
    width: 16px;
    height: 16px;
  }

  .video-item {
    flex-direction: column;
    gap: 12px;
  }

  .video-thumbnail {
    width: 100%;
    height: 180px;
  }

  .video-details {
    min-height: auto;
  }

  .search-bar {
    flex-direction: column;
    gap: 12px;
  }

  .search-button {
    width: 100%;
  }
}

@media (max-width: 480px) {
  .container {
    padding: 24px 12px;
  }

  .action-buttons {
    flex-direction: column;
    gap: 8px;
  }

  .action-btn {
    justify-content: center;
    width: 100%;
  }

  .video-item {
    padding: 12px;
  }

  .video-title {
    font-size: 0.9rem;
  }
}
</style>