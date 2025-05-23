<template>
  <div class="container">
    <div class="back-link mb-3" @click="goBack">← 뒤로가기</div>

    <div class="channel-header">
      <h2>즐겨찾는 채널</h2>
      <button class="channel-refresh" @click="refreshChannels">
        ⟳ 채널 새로고침
      </button>
    </div>

    <p class="channel-count">
      총 <strong>{{ favoriteChannels.length }}</strong>개의 채널을 저장했습니다.
    </p>

    <div v-if="favoriteChannels.length === 0" class="text-center my-5">
      <p>아직 저장한 채널이 없습니다.</p>
    </div>

    <div v-else>
      <div
        v-for="channel in favoriteChannels"
        :key="channel.id"
        class="channel-item"
        @click="goToChannel(channel.id)"
      >
        <div class="channel-meta">
          <img
            v-if="channel.thumbnails?.default?.url"
            :src="channel.thumbnails.default.url"
            alt="Channel thumbnail"
            class="rounded-circle"
            width="48"
            height="48"
            @error="onProfileImageError"
          />
          <div v-else class="channel-placeholder">
            {{ getInitial(channel.title) }}
          </div>
          <div>
            <div class="channel-title">{{ channel.title }}</div>
            <div v-if="channel.statistics?.subscriberCount" class="channel-subs">
              구독자 {{ formatNumber(channel.statistics.subscriberCount) }}명
            </div>
          </div>
        </div>
        <button class="btn btn-outline-danger btn-sm" @click.stop="removeChannel(channel.id)">
          삭제
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useYoutubeStore } from '../stores/youtubeStore'

const router = useRouter()
const youtubeStore = useYoutubeStore()
const favoriteChannels = ref([])
const defaultProfileImage = 'https://via.placeholder.com/48x48?text=No+Image'

// ✅ 뒤로가기 기능
const goBack = () => router.back()

const getInitial = (title) => {
  return title?.charAt(0).toUpperCase() || '?'
}

const onProfileImageError = (event) => {
  event.target.src = defaultProfileImage
}

const formatNumber = (num) => {
  return new Intl.NumberFormat('ko-KR').format(num || 0)
}

const goToChannel = (channelId) => {
  if (channelId) {
    router.push({ name: 'ChannelDetail', params: { id: channelId } })
  }
}

const removeChannel = (id) => {
  let saved = JSON.parse(localStorage.getItem('favoriteChannels') || '[]')
  saved = saved.filter(c => c.id !== id)
  localStorage.setItem('favoriteChannels', JSON.stringify(saved))
  favoriteChannels.value = saved
}

const refreshChannels = () => {
  loadSavedChannels()
}

const loadSavedChannels = () => {
  const stored = localStorage.getItem('favoriteChannels')
  if (stored) {
    const channels = JSON.parse(stored).filter(c => c.id)
    favoriteChannels.value = channels
  } else {
    favoriteChannels.value = []
  }
}

onMounted(() => {
  loadSavedChannels()
  youtubeStore.loadGapiClient()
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

.channel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}

h2 {
  font-size: 1.75rem;
  font-weight: 600;
  color: #111827;
  margin: 0;
}

.channel-refresh {
  font-size: 0.875rem;
  font-weight: 500;
  color: #3b82f6;
  background: none;
  border: none;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 4px;
  transition: color 0.2s ease;
  text-decoration: none;
}

.channel-refresh:hover {
  color: #2563eb;
  text-decoration: none;
}

.channel-count {
  font-size: 0.875rem;
  color: #6b7280;
  margin-bottom: 20px;
}
.channel-count strong {
  color: #1f2937;
  font-weight: 500;
}

.channel-item {
  background-color: #f9fafb;
  border-radius: 12px;
  padding: 14px 20px;
  margin-bottom: 16px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  transition: transform 0.2s ease, box-shadow 0.3s ease;
  cursor: pointer;
  box-shadow: 0 1px 6px rgba(0, 0, 0, 0.04);
}

.channel-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.06);
}

.channel-meta {
  display: flex;
  align-items: center;
  gap: 16px;
}

.channel-placeholder {
  width: 48px;
  height: 48px;
  background-color: #6b7280;
  color: #ffffff;
  border-radius: 50%;
  font-weight: 600;
  font-size: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.channel-title {
  font-size: 1rem;
  font-weight: 600;
  color: #1f2937;
}

.channel-subs {
  font-size: 0.85rem;
  color: #6b7280;
}

.btn {
  font-size: 0.85rem;
  padding: 6px 12px;
  border-radius: 8px;
  transition: all 0.2s ease;
}

.btn-outline-danger {
  color: #ef4444;
  border: 1px solid #fca5a5;
  background-color: #ffffff;
}

.btn-outline-danger:hover {
  background-color: #fef2f2;
  color: #dc2626;
}
</style>
