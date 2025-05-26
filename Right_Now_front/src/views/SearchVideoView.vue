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
          구독한 채널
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
      <!-- 글래스모피즘 검색 버튼 (레드/핑크 테마) -->
      <div class="button-wrap video-theme">
        <button @click="searchVideos">
          <span>검색</span>
        </button>
        <div class="button-shadow"></div>
      </div>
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
    localStorage.setItem('searchQuery', searchQuery.value)
    
    await youtubeStore.searchVideos(searchQuery.value)
    
    // 검색 결과 저장
    if (youtubeStore.searchResults.length > 0) {
      localStorage.setItem('searchResults', JSON.stringify(youtubeStore.searchResults))
    }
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
  
  // 저장된 검색 결과 복원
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

/* ========== 글래스모피즘 검색 버튼 스타일 (레드/핑크 테마) ========== */

/* CSS 커스텀 속성 정의 */
@property --angle-1 {
  syntax: "<angle>";
  inherits: false;
  initial-value: -75deg;
}

@property --angle-2 {
  syntax: "<angle>";
  inherits: false;
  initial-value: -45deg;
}

/* 글래스모피즘 버튼 컨테이너 */
.button-wrap {
  position: relative;
  z-index: 2;
  border-radius: 999vw;
  background: transparent;
  pointer-events: none;
  transition: all 400ms cubic-bezier(0.25, 1, 0.5, 1);
  min-width: 80px;
  flex-shrink: 0;
}

/* 버튼 그림자 컨테이너 */
.button-shadow {
  --shadow-cuttoff-fix: 2em;
  position: absolute;
  width: calc(100% + var(--shadow-cuttoff-fix));
  height: calc(100% + var(--shadow-cuttoff-fix));
  top: calc(0% - var(--shadow-cuttoff-fix) / 2);
  left: calc(0% - var(--shadow-cuttoff-fix) / 2);
  filter: blur(clamp(2px, 0.125em, 12px));
  overflow: visible;
  pointer-events: none;
}

/* 그림자 */
.button-shadow::after {
  content: "";
  position: absolute;
  z-index: 0;
  inset: 0;
  border-radius: 999vw;
  background: linear-gradient(180deg, rgba(0, 0, 0, 0.2), rgba(0, 0, 0, 0.1));
  width: calc(100% - var(--shadow-cuttoff-fix) - 0.25em);
  height: calc(100% - var(--shadow-cuttoff-fix) - 0.25em);
  top: calc(var(--shadow-cuttoff-fix) - 0.5em);
  left: calc(var(--shadow-cuttoff-fix) - 0.875em);
  padding: 0.125em;
  box-sizing: border-box;
  mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
  mask-composite: exclude;
  transition: all 400ms cubic-bezier(0.25, 1, 0.5, 1);
  overflow: visible;
  opacity: 1;
}

/* 버튼 기본 스타일 */
.button-wrap button {
  --border-width: clamp(1px, 0.0625em, 4px);
  all: unset;
  cursor: pointer;
  position: relative;
  pointer-events: auto;
  z-index: 3;
  background: linear-gradient(
    -75deg,
    rgba(255, 255, 255, 0.05),
    rgba(255, 255, 255, 0.2),
    rgba(255, 255, 255, 0.05)
  );
  border-radius: 999vw;
  box-shadow: inset 0 0.125em 0.125em rgba(0, 0, 0, 0.05),
    inset 0 -0.125em 0.125em rgba(255, 255, 255, 0.5),
    0 0.25em 0.125em -0.125em rgba(0, 0, 0, 0.2),
    0 0 0.1em 0.25em inset rgba(255, 255, 255, 0.2),
    0 0 0 0 rgba(255, 255, 255, 1);
  backdrop-filter: blur(clamp(1px, 0.125em, 4px));
  transition: all 400ms cubic-bezier(0.25, 1, 0.5, 1);
}

.button-wrap button:hover {
  transform: scale(0.975);
  backdrop-filter: blur(0.01em);
  box-shadow: inset 0 0.125em 0.125em rgba(0, 0, 0, 0.05),
    inset 0 -0.125em 0.125em rgba(255, 255, 255, 0.5),
    0 0.15em 0.05em -0.1em rgba(0, 0, 0, 0.25),
    0 0 0.05em 0.1em inset rgba(255, 255, 255, 0.5),
    0 0 0 0 rgba(255, 255, 255, 1);
}

/* 버튼 텍스트 */
.button-wrap button span {
  position: relative;
  display: block;
  user-select: none;
  font-family: "Inter", sans-serif;
  letter-spacing: -0.05em;
  font-weight: 500;
  font-size: 16px;
  color: rgba(50, 50, 50, 1);
  text-shadow: 0em 0.25em 0.05em rgba(0, 0, 0, 0.1);
  transition: all 400ms cubic-bezier(0.25, 1, 0.5, 1);
  padding-inline: 1.5em;
  padding-block: 0.75em;
  white-space: nowrap;
}

.button-wrap button:hover span {
  text-shadow: 0.025em 0.025em 0.025em rgba(0, 0, 0, 0.12);
}

/* 레드/핑크 테마 전용 스타일 */
.button-wrap.video-theme button {
  background: linear-gradient(
    -75deg,
    rgba(239, 68, 68, 0.05),
    rgba(239, 68, 68, 0.2),
    rgba(239, 68, 68, 0.05)
  );
}

.button-wrap.video-theme button span {
  color: rgba(185, 28, 28, 1);
}

/* 텍스트 글로우 효과 */
.button-wrap button span::after {
  content: "";
  display: block;
  position: absolute;
  z-index: 1;
  width: calc(100% - var(--border-width));
  height: calc(100% - var(--border-width));
  top: calc(0% + var(--border-width) / 2);
  left: calc(0% + var(--border-width) / 2);
  box-sizing: border-box;
  border-radius: 999vw;
  overflow: clip;
  background: linear-gradient(
    var(--angle-2),
    rgba(255, 255, 255, 0) 0%,
    rgba(255, 255, 255, 0.5) 40% 50%,
    rgba(255, 255, 255, 0) 55%
  );
  z-index: 3;
  mix-blend-mode: screen;
  pointer-events: none;
  background-size: 200% 200%;
  background-position: 0% 50%;
  background-repeat: no-repeat;
  transition: background-position 500ms cubic-bezier(0.25, 1, 0.5, 1),
    --angle-2 500ms cubic-bezier(0.25, 1, 0.5, 1);
}

.button-wrap.video-theme button span::after {
  background: linear-gradient(
    var(--angle-2),
    rgba(239, 68, 68, 0) 0%,
    rgba(239, 68, 68, 0.5) 40% 50%,
    rgba(239, 68, 68, 0) 55%
  );
}

.button-wrap button:hover span::after {
  background-position: 25% 50%;
}

.button-wrap button:active span::after {
  background-position: 50% 15%;
  --angle-2: -15deg;
}

/* 버튼 테두리 */
.button-wrap button::after {
  content: "";
  position: absolute;
  z-index: 1;
  inset: 0;
  border-radius: 999vw;
  width: calc(100% + var(--border-width));
  height: calc(100% + var(--border-width));
  top: calc(0% - var(--border-width) / 2);
  left: calc(0% - var(--border-width) / 2);
  padding: var(--border-width);
  box-sizing: border-box;
  background: conic-gradient(
      from var(--angle-1) at 50% 50%,
      rgba(0, 0, 0, 0.5),
      rgba(0, 0, 0, 0) 5% 40%,
      rgba(0, 0, 0, 0.5) 50%,
      rgba(0, 0, 0, 0) 60% 95%,
      rgba(0, 0, 0, 0.5)
    ),
    linear-gradient(180deg, rgba(255, 255, 255, 0.5), rgba(255, 255, 255, 0.5));
  mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
  mask-composite: exclude;
  transition: all 400ms cubic-bezier(0.25, 1, 0.5, 1),
    --angle-1 500ms ease;
  box-shadow: inset 0 0 0 calc(var(--border-width) / 2) rgba(255, 255, 255, 0.5);
}

.button-wrap.video-theme button::after {
  background: conic-gradient(
      from var(--angle-1) at 50% 50%,
      rgba(239, 68, 68, 0.5),
      rgba(239, 68, 68, 0) 5% 40%,
      rgba(239, 68, 68, 0.5) 50%,
      rgba(239, 68, 68, 0) 60% 95%,
      rgba(239, 68, 68, 0.5)
    ),
    linear-gradient(180deg, rgba(239, 68, 68, 0.3), rgba(239, 68, 68, 0.3));
}

.button-wrap button:hover::after {
  --angle-1: -125deg;
}

.button-wrap button:active::after {
  --angle-1: -75deg;
}

/* 그림자 호버 효과 */
.button-wrap:has(button:hover) .button-shadow {
  filter: blur(clamp(2px, 0.0625em, 6px));
  transition: filter 400ms cubic-bezier(0.25, 1, 0.5, 1);
}

.button-wrap:has(button:hover) .button-shadow::after {
  top: calc(var(--shadow-cuttoff-fix) - 0.875em);
  opacity: 1;
}

/* 3D 회전 효과 */
.button-wrap:has(button:active) {
  transform: rotate3d(1, 0, 0, 25deg);
}

.button-wrap:has(button:active) button {
  box-shadow: inset 0 0.125em 0.125em rgba(0, 0, 0, 0.05),
    inset 0 -0.125em 0.125em rgba(255, 255, 255, 0.5),
    0 0.125em 0.125em -0.125em rgba(0, 0, 0, 0.2),
    0 0 0.1em 0.25em inset rgba(255, 255, 255, 0.2),
    0 0.225em 0.05em 0 rgba(0, 0, 0, 0.05),
    0 0.25em 0 0 rgba(255, 255, 255, 0.75),
    inset 0 0.25em 0.05em 0 rgba(0, 0, 0, 0.15);
}

.button-wrap:has(button:active) .button-shadow {
  filter: blur(clamp(2px, 0.125em, 12px));
}

.button-wrap:has(button:active) .button-shadow::after {
  top: calc(var(--shadow-cuttoff-fix) - 0.5em);
  opacity: 0.75;
}

.button-wrap:has(button:active) span {
  text-shadow: 0.025em 0.25em 0.05em rgba(0, 0, 0, 0.12);
}

/* 모바일 디바이스 대응 */
@media (hover: none) and (pointer: coarse) {
  .button-wrap button span::after,
  .button-wrap button:active span::after {
    --angle-2: -45deg;
  }
  
  .button-wrap button::after,
  .button-wrap button:hover::after,
  .button-wrap button:active::after {
    --angle-1: -75deg;
  }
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