<template>
  <div class="container">
    <div class="back-link mb-3" @click="goBack">← 뒤로가기</div>

    <div class="channel-header">
      <h2>구독한 채널</h2>
      <button class="channel-refresh" @click="refreshChannels">
        ⟳ 채널 새로고침
      </button>
    </div>

    <p class="channel-count">
      총 <strong>{{ favoriteChannels.length }}</strong>개의 채널을 저장했습니다.
    </p>

    <div v-if="loading" class="text-center my-5">
      <div class="loading-spinner"></div>
      <p>구독 채널을 불러오는 중...</p>
    </div>

        <div v-else-if="!isUserAuthenticated" class="text-center my-5">      <p>로그인이 필요한 기능입니다.</p>      <router-link to="/login" class="btn btn-outline-primary mt-3">        🔐 로그인하기      </router-link>    </div>

    <div v-else-if="favoriteChannels.length === 0" class="text-center my-5">
      <p>아직 저장한 채널이 없습니다.</p>
    </div>

    <div v-else>
      <div
        v-for="subscription in favoriteChannels"
        :key="subscription.id"
        class="channel-item"
        @click="goToChannel(subscription)"
      >
        <div class="channel-meta">
          <!-- 채널 프로필 이미지 -->
          <img
            v-if="getChannelThumbnail(subscription)"
            :src="getChannelThumbnail(subscription)"
            :alt="getChannelName(subscription) + ' 프로필'"
            class="channel-avatar"
            @error="onImageError"
          />
          <div
            v-else
            class="channel-placeholder"
          >
            {{ getInitial(getChannelName(subscription)) }}
          </div>
          
          <div>
            <div class="channel-title">{{ getChannelName(subscription) }}</div>
            <div class="channel-description">{{ getChannelDescription(subscription) }}</div>
            <div class="subscription-date">{{ formatDate(subscription.subscribed_at) }}</div>
          </div>
        </div>
        <button class="btn btn-outline-danger btn-sm" @click.stop="removeChannel(subscription.id)">
          삭제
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
const favoriteChannels = ref([])
const loading = ref(false)

// 인증 상태 확인 (computed로 반응성 보장)
const isUserAuthenticated = computed(() => {
  const token = authStore.accessToken || localStorage.getItem('access_token')
  console.log('👤 FavoriteChannels 인증 상태:', {
    storeToken: !!authStore.accessToken,
    localToken: !!localStorage.getItem('access_token'),
    user: !!authStore.user,
    isAuthenticated: !!token
  })
  return !!token
})

// ✅ 뒤로가기 기능
const goBack = () => router.back()

// 안전한 데이터 접근을 위한 헬퍼 함수들
const getChannelThumbnail = (subscription) => {
  return subscription?.channel?.thumbnail_url || null
}

const getChannelName = (subscription) => {
  return subscription?.channel?.name || '채널 정보 없음'
}

const getChannelDescription = (subscription) => {
  return subscription?.channel?.description || '설명 없음'
}

const getChannelId = (subscription) => {
  return subscription?.channel?.channel_id || null
}

const getInitial = (title) => {
  return title?.charAt(0).toUpperCase() || '?'
}

// 이미지 로드 오류 처리
const onImageError = (event) => {
  console.log('채널 프로필 이미지 로드 실패, placeholder로 대체')
  // 이미지 로드 실패 시 placeholder div로 교체
  const img = event.target
  const placeholder = document.createElement('div')
  placeholder.className = 'channel-placeholder'
  placeholder.textContent = getInitial(img.alt.split(' ')[0]) // 채널명에서 첫 글자 추출
  img.parentNode.replaceChild(placeholder, img)
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleDateString('ko-KR', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  })
}

const goToChannel = (subscription) => {
  const channelId = getChannelId(subscription)
  if (channelId) {
    router.push({ name: 'ChannelDetail', params: { id: channelId } })
  } else {
    console.error('채널 ID가 없습니다:', subscription)
  }
}

const removeChannel = async (subscriptionId) => {
  if (confirm('이 채널 구독을 취소하시겠습니까?')) {
    const success = await youtubeStore.unsubscribeChannel(subscriptionId)
    if (success) {
      await loadSavedChannels()
    }
  }
}

const refreshChannels = () => {
  loadSavedChannels()
}

const loadSavedChannels = async () => {
  // 로그인 확인
  if (!isUserAuthenticated.value) {
    console.log('❌ 로그인이 필요한 기능입니다.')
    favoriteChannels.value = []
    return
  }

  loading.value = true
  try {
    await youtubeStore.fetchChannelSubscriptions()
    
    // 데이터 검증 및 필터링 - 더 강력한 타입 체크
    let rawChannels = youtubeStore.favoriteChannels
    
    console.log('🔍 Store에서 가져온 구독 채널 데이터:', {
      type: typeof rawChannels,
      isArray: Array.isArray(rawChannels),
      data: rawChannels
    })
    
    // rawChannels가 배열이 아닌 경우 빈 배열로 초기화
    if (!Array.isArray(rawChannels)) {
      console.warn('⚠️ favoriteChannels가 배열이 아닙니다. 빈 배열로 초기화합니다.', rawChannels)
      rawChannels = []
    }
    
    favoriteChannels.value = rawChannels.filter(subscription => {
      if (!subscription) return false
      if (!subscription.id) return false
      
      // channel 객체가 없거나 필수 필드가 없으면 로그만 남기고 포함
      if (!subscription.channel) {
        console.warn('채널 데이터가 없는 항목:', subscription)
        return true // 데이터는 표시하되 안전하게 처리
      }
      
      if (!subscription.channel.channel_id) {
        console.warn('채널 ID가 없는 항목:', subscription)
        return true
      }
      
      return true
    })
    
    console.log('✅ 구독 채널 로드 성공:', {
      total: rawChannels.length,
      valid: favoriteChannels.value.length,
      filtered: rawChannels.length - favoriteChannels.value.length
    })
    
    await fetchChannelThumbnails()
  } catch (error) {
    console.error('구독 채널 로딩 오류:', error)
    favoriteChannels.value = []
  } finally {
    loading.value = false
  }
}

// 채널 썸네일 정보 가져오기 및 업데이트
const fetchChannelThumbnails = async () => {
  if (favoriteChannels.value.length === 0) return
  
  console.log('채널 썸네일 정보 업데이트 시작')
  
  for (const subscription of favoriteChannels.value) {
    // 안전한 데이터 접근
    const channelId = getChannelId(subscription)
    if (!channelId) {
      console.warn('채널 ID가 없어 썸네일 업데이트를 건너뜁니다:', subscription)
      continue
    }
    
    // 이미 썸네일이 있으면 스킵
    if (getChannelThumbnail(subscription)) {
      continue
    }
    
    try {
      // YouTube API로 채널 정보 가져오기
      const response = await fetch(
        `https://www.googleapis.com/youtube/v3/channels?part=snippet&id=${channelId}&key=${youtubeStore.API_KEY}`
      )
      
      if (response.ok) {
        const data = await response.json()
        
        if (data.items && data.items.length > 0) {
          const channelData = data.items[0]
          
          // 썸네일 URL 업데이트
          if (channelData.snippet.thumbnails) {
            const thumbnailUrl = channelData.snippet.thumbnails.default?.url || 
                                 channelData.snippet.thumbnails.medium?.url || 
                                 channelData.snippet.thumbnails.high?.url
            
            if (thumbnailUrl && subscription.channel) {
              subscription.channel.thumbnail_url = thumbnailUrl
              console.log(`${getChannelName(subscription)} 채널 썸네일 업데이트됨`)
            }
          }
        }
      }
    } catch (error) {
      console.error(`채널 ${getChannelName(subscription)} 썸네일 가져오기 실패:`, error)
    }
  }
}

onMounted(() => {
  console.log('🔄 FavoriteChannels 마운트됨')
  loadSavedChannels()
  youtubeStore.loadGapiClient()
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
  gap: 12px;
  flex: 1;
}

.channel-avatar {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  object-fit: cover;
}

.channel-placeholder {
  width: 48px;
  height: 48px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: 600;
  font-size: 1.2rem;
  flex-shrink: 0;
}

.channel-title {
  font-size: 1rem;
  font-weight: 500;
  color: #1f2937;
  margin-bottom: 4px;
}

.channel-description {
  font-size: 0.85rem;
  color: #6b7280;
  margin-bottom: 2px;
  max-width: 300px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.subscription-date {
  font-size: 0.75rem;
  color: #9ca3af;
}

.btn {
  padding: 6px 12px;
  border-radius: 6px;
  font-size: 0.875rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
  border: 1px solid;
}

.btn-outline-danger {
  color: #dc2626;
  border-color: #fca5a5;
  background-color: transparent;
}

.btn-outline-danger:hover {
  background-color: #fef2f2;
  border-color: #f87171;
}

.btn-sm {
  padding: 4px 8px;
  font-size: 0.75rem;
}

/* 반응형 */
@media (max-width: 768px) {
  .channel-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }
  
  .channel-meta {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }
  
  .channel-item {
    flex-direction: column;
    align-items: stretch;
    gap: 12px;
  }
}

@media (max-width: 480px) {
  .container {
    padding: 24px 12px;
  }
}
</style>
