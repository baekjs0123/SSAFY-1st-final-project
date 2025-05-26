<template>
  <div class="container later-page">
    <div class="back-link mb-3" @click="goBack">← 뒤로가기</div>

    <div class="later-header">
      <h2>나중에 볼 동영상</h2>
    </div>

    <p class="later-count">
      총 <strong>{{ savedVideos.length }}</strong>개의 영상을 저장했습니다.
    </p>

    <div v-if="loading" class="text-center my-5">
      <div class="loading-spinner"></div>
      <p>저장된 동영상을 불러오는 중...</p>
    </div>

    <div v-else-if="!isUserAuthenticated" class="text-center my-5">
      <p class="empty-text">로그인이 필요한 기능입니다.</p>
      <router-link to="/login" class="btn btn-outline-primary mt-3">
        🔐 로그인하기
      </router-link>
    </div>

    <div v-else-if="savedVideos.length === 0" class="text-center my-5">
      <p class="empty-text">아직 저장된 동영상이 없습니다.</p>
      <router-link to="/search" class="btn btn-outline-primary mt-3">
        🔍 동영상 검색하기
      </router-link>
    </div>

    <div v-else class="video-grid">
      <div
        v-for="savedVideo in savedVideos"
        :key="savedVideo.id"
        class="video-card"
        @click="goToVideoDetail(savedVideo.video)"
      >
        <img
          :src="getYoutubeThumbnail(savedVideo.video.video_id)"
          :alt="savedVideo.video.title"
          class="thumbnail"
          @error="onThumbnailError"
        />
        <div class="video-info">
          <h3>{{ savedVideo.video.title }}</h3>
          <p class="channel-title">{{ savedVideo.video.channel.name }}</p>
          <p class="saved-date">{{ formatDate(savedVideo.saved_at) }}</p>
        </div>
        <button 
          class="delete-btn"
          @click.stop="deleteSavedVideo(savedVideo.id)"
          title="삭제"
        >
          ✕
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useYoutubeStore } from '../stores/youtubeStore'
import { useAuthStore } from '../stores/authStore'

const router = useRouter()
const youtubeStore = useYoutubeStore()
const authStore = useAuthStore()
const savedVideos = ref([])
const loading = ref(false)

// 인증 상태 확인 (computed로 반응성 보장)
const isUserAuthenticated = computed(() => {
  const token = authStore.accessToken || localStorage.getItem('access_token')
  console.log('👤 LaterView 인증 상태:', {
    storeToken: !!authStore.accessToken,
    localToken: !!localStorage.getItem('access_token'),
    user: !!authStore.user,
    isAuthenticated: !!token
  })
  return !!token
})

const goBack = () => router.back()

const goToVideoDetail = (video) => {
  // 비디오 데이터를 YouTube API 형식으로 변환
  const videoData = {
    id: { videoId: video.video_id },
    snippet: {
      title: video.title,
      channelTitle: video.channel.name,
      channelId: video.channel.channel_id,
      publishedAt: video.published_at,
      thumbnails: {
        medium: { url: getYoutubeThumbnail(video.video_id) }
      }
    }
  }
  
  youtubeStore.setDecodedVideo(videoData)
  router.push({ name: 'VideoDetail', params: { id: video.video_id } })
}

const deleteSavedVideo = async (savedVideoId) => {
  if (confirm('이 동영상을 삭제하시겠습니까?')) {
    const success = await youtubeStore.deleteSavedVideo(savedVideoId)
    if (success) {
      await loadSavedVideos()
    }
  }
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleDateString('ko-KR', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  })
}

const getYoutubeThumbnail = (videoId) => {
  return `https://img.youtube.com/vi/${videoId}/mqdefault.jpg`
}

const onThumbnailError = (event) => {
  console.error('YouTube 썸네일 로드 실패')
  event.target.src = 'https://via.placeholder.com/320x180/f3f4f6/9ca3af?text=No+Image'
}

const loadSavedVideos = async () => {
  // 로그인 확인
  if (!isUserAuthenticated.value) {
    console.log('❌ 로그인이 필요한 기능입니다.')
    savedVideos.value = []
    return
  }

  loading.value = true
  try {
    await youtubeStore.fetchSavedVideos()
    savedVideos.value = youtubeStore.savedVideos
    console.log('✅ 저장된 동영상 로드 성공:', savedVideos.value.length)
  } catch (error) {
    console.error('저장된 동영상 로딩 오류:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  console.log('🔄 LaterView 마운트됨')
  loadSavedVideos()
})
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600&display=swap');

.container {
  padding: 32px 24px;
  max-width: 1400px;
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

.later-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}

.later-header h2 {
  font-size: 1.75rem;
  font-weight: 600;
  color: #111827;
  margin: 0;
}

.later-count {
  font-size: 0.875rem;
  color: #6b7280;
  margin-bottom: 24px;
}
.later-count strong {
  color: #1f2937;
  font-weight: 500;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 4px solid rgba(99, 102, 241, 0.1);
  border-left-color: #3b82f6;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.empty-text {
  color: #6b7280;
  font-size: 1rem;
}

.btn-outline-primary {
  padding: 10px 20px;
  background-color: #ffffff;
  color: #3b82f6;
  border: 1px solid #93c5fd;
  border-radius: 8px;
  font-weight: 500;
  font-size: 1rem;
  transition: background-color 0.2s ease, color 0.2s ease;
}
.btn-outline-primary:hover {
  background-color: #f0f9ff;
  color: #2563eb;
}

.video-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: 20px;
}

.video-card {
  background-color: #f9fafb;
  border-radius: 12px;
  overflow: hidden;
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
  box-shadow: 0 1px 6px rgba(0, 0, 0, 0.04);
  display: flex;
  flex-direction: column;
  height: 100%;
  position: relative;
}

.video-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 6px 18px rgba(0, 0, 0, 0.08);
}

.thumbnail {
  width: 100%;
  aspect-ratio: 16 / 9;
  object-fit: cover;
  display: block;
}

.video-info {
  padding: 14px 16px;
  flex-grow: 1;
}

.video-info h3 {
  font-size: 0.95rem;
  font-weight: 500;
  color: #1f2937;
  margin-bottom: 6px;
  line-height: 1.4;
}

.channel-title {
  font-size: 0.85rem;
  color: #6b7280;
  margin-bottom: 4px;
}

.saved-date {
  font-size: 0.75rem;
  color: #9ca3af;
  margin: 0;
}

.delete-btn {
  position: absolute;
  top: 8px;
  right: 8px;
  background: rgba(239, 68, 68, 0.9);
  color: white;
  border: none;
  border-radius: 50%;
  width: 24px;
  height: 24px;
  font-size: 12px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.2s ease;
}

.video-card:hover .delete-btn {
  opacity: 1;
}

.delete-btn:hover {
  background: rgba(220, 38, 38, 1);
}

/* 반응형 */
@media (max-width: 768px) {
  .btn-outline-primary {
    width: 100%;
  }
}

@media (max-width: 480px) {
  .container {
    padding: 24px 12px;
  }

  .video-grid {
    grid-template-columns: 1fr;
  }
}
</style>
