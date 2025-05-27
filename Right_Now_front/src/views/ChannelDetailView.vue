<template>
  <div class="channel-page">
    <div class="back-link mb-3" @click="goBack">← 뒤로가기</div>

    <!-- 로딩 중 -->
    <div v-if="loading" class="text-center mt-5 py-5">
      <p>채널 정보를 불러오는 중입니다...</p>
    </div>

    <!-- 에러 발생 -->
    <div v-else-if="error" class="alert-error">
      <p>{{ error }}</p>
    </div>

    <!-- 채널 정보 없음 -->
    <div v-else-if="!channelDetail" class="alert-warning">
      <p>채널 정보를 찾을 수 없습니다.</p>
    </div>

    <!-- 채널 정보 표시 -->
    <div v-else class="channel-detail">
      <!-- 배너 -->
      <div class="channel-banner">
        <img :src="bannerImage" alt="채널 배너" @error="onBannerImageError" />
      </div>

      <!-- 프로필 & 기본정보 -->
      <div class="channel-header">
        <img :src="profileImage" alt="채널 프로필" class="channel-avatar" @error="onProfileImageError" />
        <div class="channel-info">
          <h2>{{ channelDetail.snippet.title }}</h2>
          <p class="meta">
            구독자 {{ formatNumber(subscribers) }}명 • 동영상 {{ formatNumber(videoCount) }}개
          </p>
        </div>
        <div class="channel-action">
          <button v-if="isChannelSaved" @click="removeChannel" class="btn-outline">
            구독 취소
          </button>
          <button v-else @click="saveChannel" class="btn-primary">
            구독
          </button>
        </div>
      </div>

      <!-- 설명 -->
      <div class="channel-description">
        <h3>채널 설명</h3>
        <p>{{ channelDetail.snippet.description || '채널 설명이 없습니다.' }}</p>
      </div>

      <!-- 동영상 목록 -->
      <div class="channel-videos">
        <h3>최근 업로드한 동영상</h3>

        <div v-if="channelVideos.length === 0" class="no-results">
          <p>동영상이 없습니다.</p>
        </div>

        <div v-else class="video-grid">
          <div v-for="video in decodedVideos" :key="video.id.videoId" class="video-card" @click="goToVideoDetail(video)">
            <img
              :src="video.snippet.thumbnails.medium.url"
              :alt="video.snippet.title"
              class="thumbnail"
              @error="onVideoThumbnailError"
            />
            <div class="video-info">
              <h4>{{ video.snippet.title }}</h4>
              <p class="date">{{ formatDate(video.snippet.publishedAt) }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useYoutubeStore } from '../stores/youtubeStore'
import { showWarning } from '@/utils/notifications'

const route = useRoute()
const router = useRouter()
const youtubeStore = useYoutubeStore()

const channelId = computed(() => route.params.id)
const loading = computed(() => youtubeStore.loading)
const error = ref(null)
const channelDetail = computed(() => youtubeStore.channelDetail)
const channelVideos = computed(() => youtubeStore.channelVideos)
const isChannelSaved = ref(false)

const defaultProfileImage = 'https://via.placeholder.com/80x80?text=No+Image'
const defaultBannerImage = 'https://via.placeholder.com/1200x200/6c757d/ffffff?text=No+Banner'
const defaultThumbnail = 'https://via.placeholder.com/320x180?text=No+Thumbnail'

const profileImage = computed(() => channelDetail.value?.snippet?.thumbnails?.default?.url || defaultProfileImage)
const bannerImage = computed(() => channelDetail.value?.brandingSettings?.image?.bannerExternalUrl || defaultBannerImage)
const subscribers = computed(() => channelDetail.value?.statistics?.subscriberCount || 0)
const videoCount = computed(() => channelDetail.value?.statistics?.videoCount || 0)

const onProfileImageError = e => (e.target.src = defaultProfileImage)
const onBannerImageError = e => (e.target.src = defaultBannerImage)
const onVideoThumbnailError = e => (e.target.src = defaultThumbnail)

const decodeHtml = html => {
  if (!html) return ''
  const doc = new DOMParser().parseFromString(html, 'text/html')
  return doc.body.textContent || ''
}

const decodedVideos = computed(() => {
  return channelVideos.value.map(video => ({
    ...video,
    snippet: {
      ...video.snippet,
      title: decodeHtml(video.snippet.title),
      description: decodeHtml(video.snippet.description),
      channelTitle: decodeHtml(video.snippet.channelTitle)
    }
  }))
})

const formatNumber = num => new Intl.NumberFormat('ko-KR').format(num || 0)
const formatDate = dateStr => new Date(dateStr).toLocaleDateString('ko-KR', { year: 'numeric', month: 'long', day: 'numeric' })

const checkIfChannelSaved = async () => {
  // 로그인하지 않은 사용자는 구독 상태 확인 불가
  if (!youtubeStore.isAuthenticated()) {
    isChannelSaved.value = false
    return
  }

  try {
    // 서버에서 구독 채널 목록 가져오기
    await youtubeStore.fetchChannelSubscriptions()
    
    // 현재 채널이 구독 목록에 있는지 확인
    isChannelSaved.value = youtubeStore.favoriteChannels.some(
      subscription => subscription.channel.channel_id === channelId.value
    )
    
    console.log('구독 상태 확인 완료:', isChannelSaved.value)
  } catch (error) {
    console.error('구독 상태 확인 중 오류:', error)
    isChannelSaved.value = false
  }
}

const saveChannel = async () => {
  if (!youtubeStore.isAuthenticated()) {
    showWarning('로그인이 필요한 기능입니다.')
    return
  }

  if (!channelDetail.value) {
    console.error('채널 정보가 없어 구독할 수 없습니다.')
    return
  }

  try {
    const channelData = {
      id: channelId.value,
      snippet: {
        title: channelDetail.value.snippet.title,
        description: channelDetail.value.snippet.description || ''
      }
    }

    const success = await youtubeStore.subscribeChannel(channelData)
    if (success) {
      isChannelSaved.value = true
      console.log('채널 구독 성공')
    } else {
      console.error('채널 구독 실패')
    }
  } catch (error) {
    console.error('채널 구독 중 오류:', error)
  }
}

const removeChannel = async () => {
  if (!youtubeStore.isAuthenticated()) {
    showWarning('로그인이 필요한 기능입니다.')
    return
  }

  try {
    // 현재 구독 목록에서 해당 채널 찾기
    await youtubeStore.fetchChannelSubscriptions()
    const subscription = youtubeStore.favoriteChannels.find(
      sub => sub.channel.channel_id === channelId.value
    )

    if (subscription) {
      const success = await youtubeStore.unsubscribeChannel(subscription.id)
      if (success) {
        isChannelSaved.value = false
        console.log('채널 구독 취소 성공')
      } else {
        console.error('채널 구독 취소 실패')
      }
    }
  } catch (error) {
    console.error('채널 구독 취소 중 오류:', error)
  }
}

const goToVideoDetail = (video) => {
  youtubeStore.setDecodedVideo(video)
  router.push({ name: 'VideoDetail', params: { id: video.id.videoId } })
}

const goBack = () => router.back()

const loadChannelData = async () => {
  if (!channelId.value) {
    error.value = '채널 ID가 유효하지 않습니다.'
    return
  }
  try {
    error.value = null
    await youtubeStore.getChannelDetails(channelId.value)
    await checkIfChannelSaved()
  } catch (err) {
    error.value = '채널 정보를 로드하는 중 오류가 발생했습니다.'
  }
}

onMounted(() => {
  youtubeStore.loadGapiClient()
  loadChannelData()
})

watch(channelId, () => {
  loadChannelData()
})
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600&display=swap');

.channel-page {
  font-family: 'Be Vietnam Pro', sans-serif;
  padding: 32px 24px;
  max-width: 1400px;
  margin: 32px auto;
  color: #1f2937;
  min-height: 100vh;
  background-color: #ffffff;
  border-radius: 12px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.04);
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
.alert-error,
.alert-warning {
  text-align: center;
  padding: 40px 20px;
  font-size: 1rem;
  color: #6b7280;
}

.alert-error {
  color: #ef4444;
}

.alert-warning {
  color: #f59e0b;
}

.channel-banner {
  width: 100%;
  height: 150px;
  border-radius: 12px;
  overflow: hidden;
  margin-bottom: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.channel-banner img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.channel-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 32px;
  padding: 20px;
  background-color: #f9fafb;
  border-radius: 12px;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.04);
}

.channel-avatar {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  object-fit: cover;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.channel-info {
  flex: 1;
}

.channel-info h2 {
  font-size: 1.5rem;
  font-weight: 600;
  margin-bottom: 8px;
  color: #111827;
}

.channel-info .meta {
  font-size: 0.9rem;
  color: #6b7280;
}

.channel-action {
  flex-shrink: 0;
}

.btn-primary,
.btn-outline {
  padding: 10px 20px;
  border-radius: 8px;
  font-size: 0.9rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
  border: none;
}

.btn-primary {
  background-color: #3b82f6;
  color: #ffffff;
}
.btn-primary:hover {
  background-color: #2563eb;
}

.btn-outline {
  background-color: #ffffff;
  color: #6b7280;
  border: 1px solid #d1d5db;
}
.btn-outline:hover {
  background-color: #f3f4f6;
  color: #374151;
}

.channel-description {
  margin-bottom: 32px;
  padding: 20px;
  background-color: #f9fafb;
  border-radius: 12px;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.03);
}

.channel-description h3 {
  font-size: 1.2rem;
  font-weight: 600;
  margin-bottom: 12px;
  color: #111827;
}

.channel-description p {
  color: #374151;
  line-height: 1.6;
  margin: 0;
}

.channel-videos {
  margin-top: 32px;
}

.channel-videos h3 {
  font-size: 1.2rem;
  font-weight: 600;
  margin-bottom: 20px;
  color: #111827;
}

.no-results {
  text-align: center;
  padding: 40px 20px;
  color: #6b7280;
}

.video-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
}

.video-card {
  background-color: #f9fafb;
  border-radius: 12px;
  overflow: hidden;
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.video-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.08);
}

.video-card .thumbnail {
  width: 100%;
  aspect-ratio: 16 / 9;
  object-fit: cover;
}

.video-info {
  padding: 16px;
}

.video-info h4 {
  font-size: 0.95rem;
  font-weight: 500;
  color: #1f2937;
  margin-bottom: 8px;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.video-info .date {
  font-size: 0.8rem;
  color: #9ca3af;
  margin: 0;
}

/* 반응형 처리 */
@media (max-width: 768px) {
  .channel-header {
    flex-direction: column;
    text-align: center;
    gap: 16px;
  }

  .channel-action {
    align-self: stretch;
  }

  .btn-primary,
  .btn-outline {
    width: 100%;
  }

  .video-grid {
    grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
    gap: 16px;
  }
}

@media (max-width: 480px) {
  .channel-page {
    padding: 24px 12px;
  }

  .channel-avatar {
    width: 60px;
    height: 60px;
  }

  .channel-info h2 {
    font-size: 1.25rem;
  }

  .video-grid {
    grid-template-columns: 1fr;
  }
}
</style>
