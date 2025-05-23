<template>
  <div class="container later-page">
    <div class="back-link mb-3" @click="goBack">← 뒤로가기</div>

    <div class="later-header">
      <h2>나중에 볼 동영상</h2>
    </div>

    <p class="later-count">
      총 <strong>{{ savedVideos.length }}</strong>개의 영상을 저장했습니다.
    </p>

    <div v-if="savedVideos.length === 0" class="text-center my-5">
      <p class="empty-text">아직 저장된 동영상이 없습니다.</p>
      <router-link to="/search" class="btn btn-outline-primary mt-3">
        🔍 동영상 검색하기
      </router-link>
    </div>

    <div v-else class="video-grid">
      <div
        v-for="video in savedVideos"
        :key="video.id.videoId"
        class="video-card"
        @click="goToVideoDetail(video)"
      >
        <img
          :src="video.snippet.thumbnails.medium.url"
          :alt="video.snippet.title"
          class="thumbnail"
        />
        <div class="video-info">
          <h3>{{ video.snippet.title }}</h3>
          <p class="channel-title">{{ video.snippet.channelTitle }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useYoutubeStore } from '../stores/youtubeStore'

const router = useRouter()
const goBack = () => router.back()
const youtubeStore = useYoutubeStore()
const savedVideos = ref([])

const goToVideoDetail = (video) => {
  youtubeStore.setDecodedVideo(video)
  router.push({ name: 'VideoDetail', params: { id: video.id.videoId } })
}

const loadSavedVideos = () => {
  const videos = JSON.parse(localStorage.getItem('savedVideos') || '[]')
  savedVideos.value = videos
}

onMounted(() => {
  loadSavedVideos()
  window.addEventListener('storage', (event) => {
    if (event.key === 'savedVideos') {
      loadSavedVideos()
    }
  })
})
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600&display=swap');

.container {
  padding: 32px 24px;
  max-width: 1000px;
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

  .video-info h3 {
    font-size: 0.85rem;
  }
}
</style>
