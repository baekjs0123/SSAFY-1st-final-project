import { defineStore } from 'pinia'
import { useAuthStore } from './authStore'

export const useYoutubeStore = defineStore('youtube', {
  state: () => ({
    searchResults: [],
    videoDetail: null,
    channelDetail: null,
    channelVideos: [],
    decodedVideo: null,
    savedVideos: [],
    favoriteChannels: [],
    loading: false,
    error: null,
    API_KEY: import.meta.env.VITE_YOUTUBE_API_KEY,
    gapiLoaded: false,
    gapiInitialized: false,
    keywordSearchResults: [], // 홈페이지 키워드 검색 결과
  }),
  
  actions: {
    // API 기본 설정
    getApiHeaders() {
      const authStore = useAuthStore()
      const token = authStore.accessToken || localStorage.getItem('access_token')
      console.log('🔧 API 헤더 생성:', {
        token: token ? `${token.substring(0, 10)}...` : 'null'
      })
      return {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      }
    },

    // 로그인 상태 확인
    isAuthenticated() {
      const authStore = useAuthStore()
      const token = authStore.accessToken || localStorage.getItem('access_token')
      console.log('🔍 인증 상태 확인:', {
        storeToken: !!authStore.accessToken,
        localToken: !!localStorage.getItem('access_token'),
        user: !!authStore.user,
        isAuthenticated: !!token
      })
      return !!token
    },

    // 나중에 볼 동영상 목록 가져오기
    async fetchSavedVideos() {
      if (!this.isAuthenticated()) {
        console.log('인증되지 않은 사용자 - 저장된 동영상 목록 요청 건너뜀')
        return
      }

      this.loading = true
      try {
        const response = await fetch('http://localhost:8000/content/saved-videos/', {
          headers: this.getApiHeaders()
        })
        
        if (response.ok) {
          const data = await response.json()
          console.log('저장된 동영상 목록:', data.results)
          this.savedVideos = data.results
        } else if (response.status === 401) {
          throw new Error('로그인이 필요합니다.')
        } else {
          throw new Error('저장된 동영상을 불러올 수 없습니다.')
        }
      } catch (error) {
        console.error('저장된 동영상 로딩 오류:', error)
        this.error = error.message
      } finally {
        this.loading = false
      }
    },

    // 동영상 저장하기
    async saveVideo(videoData) {
      if (!this.isAuthenticated()) {
        console.log('인증되지 않은 사용자 - 동영상 저장 불가')
        return false
      }

      try {
        const response = await fetch('http://localhost:8000/content/saved-videos/', {
          method: 'POST',
          headers: this.getApiHeaders(),
          body: JSON.stringify({
            video_id: videoData.id,
            channel_id: videoData.snippet.channelId,
            title: videoData.snippet.title,
            published_at: videoData.snippet.publishedAt,
            channel_name: videoData.snippet.channelTitle,
            channel_description: videoData.snippet.description || ''
          })
        })
        
        if (response.ok) {
          await this.fetchSavedVideos() // 목록 새로고침
          return true
        } else if (response.status === 401) {
          throw new Error('로그인이 필요합니다.')
        } else {
          const errorData = await response.json()
          throw new Error(errorData.error || '동영상 저장에 실패했습니다.')
        }
      } catch (error) {
        console.error('동영상 저장 오류:', error)
        this.error = error.message
        return false
      }
    },

    // 저장된 동영상 삭제
    async deleteSavedVideo(videoId) {
      if (!this.isAuthenticated()) {
        console.log('인증되지 않은 사용자 - 동영상 삭제 불가')
        return false
      }

      try {
        const response = await fetch(`http://localhost:8000/content/saved-videos/${videoId}/`, {
          method: 'DELETE',
          headers: this.getApiHeaders()
        })
        
        if (response.ok) {
          await this.fetchSavedVideos() // 목록 새로고침
          return true
        } else if (response.status === 401) {
          throw new Error('로그인이 필요합니다.')
        } else {
          throw new Error('동영상 삭제에 실패했습니다.')
        }
      } catch (error) {
        console.error('동영상 삭제 오류:', error)
        this.error = error.message
        return false
      }
    },

    // 채널 구독 목록 가져오기
    async fetchChannelSubscriptions() {
      if (!this.isAuthenticated()) {
        console.log('인증되지 않은 사용자 - 구독 채널 목록 요청 건너뜀')
        return
      }

      this.loading = true
      try {
        const response = await fetch('http://localhost:8000/content/channel-subscriptions/', {
          headers: this.getApiHeaders()
        })
        
        if (response.ok) {
          const data = await response.json()
          this.favoriteChannels = data.results
        } else if (response.status === 401) {
          throw new Error('로그인이 필요합니다.')
        } else {
          throw new Error('구독 채널을 불러올 수 없습니다.')
        }
      } catch (error) {
        console.error('구독 채널 로딩 오류:', error)
        this.error = error.message
      } finally {
        this.loading = false
      }
    },

    // 채널 구독하기
    async subscribeChannel(channelData) {
      if (!this.isAuthenticated()) {
        console.log('인증되지 않은 사용자 - 채널 구독 불가')
        return false
      }

      try {
        // 채널 썸네일 정보 가져오기
        let thumbnailUrl = null
        if (channelData.snippet?.thumbnails) {
          thumbnailUrl = channelData.snippet.thumbnails.default?.url || 
                        channelData.snippet.thumbnails.medium?.url || 
                        channelData.snippet.thumbnails.high?.url
        }

        // 썸네일이 없다면 YouTube API로 가져오기 시도
        if (!thumbnailUrl && channelData.id) {
          try {
            const response = await fetch(
              `https://www.googleapis.com/youtube/v3/channels?part=snippet&id=${channelData.id}&key=${this.API_KEY}`
            )
            
            if (response.ok) {
              const data = await response.json()
              if (data.items && data.items.length > 0) {
                const channelInfo = data.items[0]
                thumbnailUrl = channelInfo.snippet.thumbnails.default?.url || 
                              channelInfo.snippet.thumbnails.medium?.url || 
                              channelInfo.snippet.thumbnails.high?.url
              }
            }
          } catch (apiError) {
            console.warn('채널 썸네일 가져오기 실패:', apiError)
          }
        }

        const response = await fetch('http://localhost:8000/content/channel-subscriptions/', {
          method: 'POST',
          headers: this.getApiHeaders(),
          body: JSON.stringify({
            channel_id: channelData.id,
            channel_name: channelData.snippet.title,
            channel_description: channelData.snippet.description || '',
            thumbnail_url: thumbnailUrl || null
          })
        })
        
        if (response.ok) {
          await this.fetchChannelSubscriptions() // 목록 새로고침
          return true
        } else if (response.status === 401) {
          throw new Error('로그인이 필요합니다.')
        } else {
          const errorData = await response.json()
          throw new Error(errorData.error || '채널 구독에 실패했습니다.')
        }
      } catch (error) {
        console.error('채널 구독 오류:', error)
        this.error = error.message
        return false
      }
    },

    // 채널 구독 취소
    async unsubscribeChannel(subscriptionId) {
      if (!this.isAuthenticated()) {
        console.log('인증되지 않은 사용자 - 채널 구독 취소 불가')
        return false
      }

      try {
        const response = await fetch(`http://localhost:8000/content/channel-subscriptions/${subscriptionId}/`, {
          method: 'DELETE',
          headers: this.getApiHeaders()
        })
        
        if (response.ok) {
          await this.fetchChannelSubscriptions() // 목록 새로고침
          return true
        } else if (response.status === 401) {
          throw new Error('로그인이 필요합니다.')
        } else {
          throw new Error('채널 구독 취소에 실패했습니다.')
        }
      } catch (error) {
        console.error('채널 구독 취소 오류:', error)
        this.error = error.message
        return false
      }
    },

    // 키워드로 YouTube 영상 검색 (프론트엔드에서 직접 Google API 호출)
    async searchVideosByKeyword(keyword) {
      this.loading = true
      this.error = null
      
      try {
        // API 키 체크
        if (!this.API_KEY) {
          throw new Error('YouTube API 키가 설정되지 않았습니다.')
        }
        
        // 1. 검색 API 호출
        const searchResponse = await fetch(
          `https://www.googleapis.com/youtube/v3/search?part=snippet&maxResults=12&q=${encodeURIComponent(keyword)}&type=video&key=${this.API_KEY}`
        )
        
        if (!searchResponse.ok) {
          const errorData = await searchResponse.json()
          if (errorData.error) {
            throw new Error(`YouTube API 오류: ${errorData.error.message}`)
          }
          throw new Error('YouTube 검색 API 요청 실패')
        }
        
        const searchData = await searchResponse.json()
        
        // 검색된 비디오 ID 목록 추출
        const videoIds = searchData.items
          .filter(item => item.id.kind === 'youtube#video')
          .map(item => item.id.videoId)
          .join(',')
          
        if (!videoIds.length) {
          this.keywordSearchResults = []
          return []
        }
        
        // 2. 비디오 상세 정보 API 호출
        const detailsResponse = await fetch(
          `https://www.googleapis.com/youtube/v3/videos?part=snippet&id=${videoIds}&key=${this.API_KEY}`
        )
        
        if (!detailsResponse.ok) {
          const errorData = await detailsResponse.json()
          if (errorData.error) {
            throw new Error(`YouTube API 오류: ${errorData.error.message}`)
          }
          throw new Error('YouTube 비디오 상세 API 요청 실패')
        }
        
        const detailsData = await detailsResponse.json()
        
        // 상세 정보가 포함된 결과 매핑
        this.keywordSearchResults = detailsData.items.map(item => ({
          id: { videoId: item.id },
          snippet: {
            title: item.snippet.title,
            description: item.snippet.description,
            channelTitle: item.snippet.channelTitle,
            channelId: item.snippet.channelId,
            publishedAt: item.snippet.publishedAt,
            thumbnails: item.snippet.thumbnails
          }
        }))
        
        return this.keywordSearchResults
      } catch (error) {
        console.error('YouTube 키워드 검색 오류:', error)
        this.error = error.message
        this.keywordSearchResults = []
        return []
      } finally {
        this.loading = false
      }
    },

    // Google API 클라이언트 로드
    loadGapiClient() {
      if (window.gapi && this.gapiLoaded) {
        console.log('GAPI 클라이언트가 이미 로드되었습니다.');
        return Promise.resolve(true);
      }
      
      this.loading = true;
      console.log('Google API 클라이언트 로드 시도');
      
      return new Promise((resolve, reject) => {
        // 이미 스크립트가 로드되었는지 확인
        if (!document.querySelector('script[src="https://apis.google.com/js/api.js"]')) {
          const script = document.createElement('script');
          script.src = 'https://apis.google.com/js/api.js';
          script.async = true;
          script.defer = true;
          
          script.onload = () => {
            console.log('GAPI 스크립트 로드 완료');
            window.gapi.load('client', () => {
              window.gapi.client.setApiKey(this.API_KEY);
              window.gapi.client.load('youtube', 'v3')
                .then(() => {
                  console.log('YouTube API 클라이언트 초기화 완료');
                  this.gapiLoaded = true;
                  this.gapiInitialized = true;
                  this.loading = false;
                  resolve(true);
                })
                .catch(error => {
                  console.error('YouTube API 클라이언트 초기화 실패:', error);
                  this.loading = false;
                  this.error = '구글 API 초기화 오류: ' + error.message;
                  reject(error);
                });
            });
          };
          
          script.onerror = (error) => {
            console.error('GAPI 스크립트 로드 실패:', error);
            this.loading = false;
            this.error = '구글 API 로드 오류';
            reject(error);
          };
          
          document.body.appendChild(script);
        } else {
          console.log('GAPI 스크립트가 이미 문서에 존재합니다.');
          // 스크립트가 이미 존재하면 초기화 시도
          if (window.gapi) {
            window.gapi.load('client', () => {
              window.gapi.client.setApiKey(this.API_KEY);
              window.gapi.client.load('youtube', 'v3')
                .then(() => {
                  console.log('YouTube API 클라이언트 초기화 완료');
                  this.gapiLoaded = true;
                  this.gapiInitialized = true;
                  this.loading = false;
                  resolve(true);
                })
                .catch(error => {
                  console.error('YouTube API 클라이언트 초기화 실패:', error);
                  this.loading = false;
                  this.error = '구글 API 초기화 오류: ' + error.message;
                  reject(error);
                });
            });
          } else {
            console.error('GAPI 스크립트가 로드되었지만, gapi 객체가 없습니다.');
            this.loading = false;
            this.error = '구글 API 구성요소가 누락되었습니다.';
            reject(new Error('GAPI 객체가 없습니다.'));
          }
        }
      });
    },
    
    // 디코딩된 비디오 데이터 저장
    setDecodedVideo(video) {
      this.decodedVideo = video
    },
    
    async searchVideos(query) {
      this.loading = true
      this.error = null
      
      try {
        // API 키 체크
        if (!this.API_KEY) {
          throw new Error('YouTube API 키가 설정되지 않았습니다. .env 파일에 VITE_YOUTUBE_API_KEY를 설정해주세요.')
        }
        
        // 1. 먼저 검색 API 호출
        const searchResponse = await fetch(
          `https://www.googleapis.com/youtube/v3/search?part=snippet&maxResults=6&q=${encodeURIComponent(query)}&type=video&key=${this.API_KEY}`
        )
        
        if (!searchResponse.ok) {
          const errorData = await searchResponse.json()
          if (errorData.error) {
            throw new Error(`YouTube API 오류: ${errorData.error.message}`)
          }
          throw new Error('YouTube 검색 API 요청 실패')
        }
        
        const searchData = await searchResponse.json()
        
        // 검색된 비디오 ID 목록 추출
        const videoIds = searchData.items
          .filter(item => item.id.kind === 'youtube#video')
          .map(item => item.id.videoId)
          .join(',')
          
        if (!videoIds.length) {
          this.searchResults = []
          return
        }
        
        // 2. 비디오 상세 정보 API 호출
        const detailsResponse = await fetch(
          `https://www.googleapis.com/youtube/v3/videos?part=snippet&id=${videoIds}&key=${this.API_KEY}`
        )
        
        if (!detailsResponse.ok) {
          const errorData = await detailsResponse.json()
          if (errorData.error) {
            throw new Error(`YouTube API 오류: ${errorData.error.message}`)
          }
          throw new Error('YouTube 비디오 상세 API 요청 실패')
        }
        
        const detailsData = await detailsResponse.json()
        
        // 상세 정보가 포함된 결과 매핑
        this.searchResults = detailsData.items.map(item => ({
          id: { videoId: item.id },
          snippet: {
            title: item.snippet.title,
            description: item.snippet.description, // 전체 설명 텍스트
            channelTitle: item.snippet.channelTitle,
            channelId: item.snippet.channelId, // 채널 ID 추가
            publishedAt: item.snippet.publishedAt,
            thumbnails: item.snippet.thumbnails
          }
        }))
        
        console.log('검색 결과:', this.searchResults)
      } catch (error) {
        console.error('YouTube 검색 오류:', error)
        this.error = error.message
        this.searchResults = [] // 오류 발생 시 결과 초기화
      } finally {
        this.loading = false
      }
    },
    
    async getVideoDetails(videoId) {
      if (!videoId) {
        console.error('비디오 ID가 제공되지 않았습니다.')
        this.error = '비디오 ID가 제공되지 않았습니다.'
        return null
      }
      
      this.loading = true
      this.error = null
      
      console.log('비디오 상세 정보 요청 시작:', videoId)
      
      try {
        // 로컬 스토리지에서 저장된 검색 결과 확인
        const storedResults = localStorage.getItem('searchResults')
        if (storedResults) {
          const parsedResults = JSON.parse(storedResults)
          const foundVideo = parsedResults.find(v => v.id.videoId === videoId)
          
          if (foundVideo) {
            console.log('로컬 스토리지에서 비디오 정보 찾음')
            this.videoDetail = {
              id: videoId,
              snippet: foundVideo.snippet
            }
            return this.videoDetail
          }
        }
        
        // API에서 정보 가져오기
        console.log('YouTube API 호출 시작:', videoId)
        const response = await fetch(
          `https://www.googleapis.com/youtube/v3/videos?part=snippet,contentDetails,statistics&id=${videoId}&key=${this.API_KEY}`
        )
        
        if (!response.ok) {
          const errorData = await response.json().catch(() => ({}))
          console.error('API 응답 오류:', errorData)
          throw new Error(`YouTube API 요청 실패 (${response.status})`)
        }
        
        const data = await response.json()
        
        if (data.items && data.items.length > 0) {
          this.videoDetail = data.items[0]
          console.log('비디오 정보 로드 성공:', this.videoDetail.snippet.title)
          return this.videoDetail
        } else {
          console.warn('비디오 정보 없음:', videoId)
          throw new Error('비디오를 찾을 수 없습니다')
        }
      } catch (error) {
        console.error('비디오 상세 정보 가져오기 오류:', error)
        this.error = error.message
        this.videoDetail = null
        return null
      } finally {
        this.loading = false
      }
    },

    // 채널 상세 정보 가져오기 (GAPI 사용 방식)
    async getChannelDetails(channelId) {
      if (!channelId) {
        console.error('채널 ID가 제공되지 않았습니다.')
        this.error = '채널 ID가 제공되지 않았습니다.'
        return null;
      }

      // videoId로 잘못 전달된 경우 먼저 해당 비디오의 채널 ID를 찾음
      if (channelId.length === 11) { // YouTube 비디오 ID 길이는 일반적으로 11자
        console.log('비디오 ID가 전달된 것으로 추정. 비디오 정보를 통해 채널 ID 확인 시도:', channelId)
        
        try {
          // 비디오 정보 가져오기
          const videoData = await this.getVideoDetails(channelId)
          
          if (videoData && videoData.snippet && videoData.snippet.channelId) {
            // 비디오에서 채널 ID 추출 성공
            const realChannelId = videoData.snippet.channelId
            console.log('비디오에서 채널 ID 추출 성공:', realChannelId)
            // 실제 채널 ID로 재귀 호출
            return this.getChannelDetails(realChannelId)
          }
        } catch (error) {
          console.error('비디오에서 채널 ID 추출 실패:', error)
        }
      }

      this.loading = true
      this.error = null
      
      console.log('채널 정보 API 호출 시작. 채널 ID:', channelId)
      
      try {
        // 1. 먼저 GAPI 방식으로 시도
        if (window.gapi && this.gapiInitialized) {
          console.log('GAPI를 사용하여 채널 정보 요청');
          try {
            const response = await window.gapi.client.youtube.channels.list({
              part: 'snippet,statistics,brandingSettings',
              id: channelId
            });
            
            if (response && response.result && response.result.items && response.result.items.length > 0) {
              this.channelDetail = response.result.items[0];
              console.log('GAPI로 채널 상세 정보 로드 성공:', this.channelDetail.snippet.title);
              
              // 채널의 동영상 목록 가져오기
              await this.getChannelVideos(channelId);
              
              return this.channelDetail;
            }
          } catch (gapiError) {
            console.warn('GAPI 방식 채널 정보 요청 실패, fetch 방식으로 전환:', gapiError);
            // GAPI 방식이 실패하면 fetch 방식으로 폴백
          }
        }
        
        // 2. GAPI가 없거나 초기화되지 않았거나 오류 발생 시 기존 fetch 방식으로 시도
        console.log('fetch 방식으로 채널 정보 요청');
        const response = await fetch(
          `https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics,brandingSettings&id=${channelId}&key=${this.API_KEY}`
        )
        
        if (!response.ok) {
          const errorData = await response.json().catch(() => ({}))
          console.error('API 응답 오류:', errorData)
          throw new Error(`YouTube 채널 API 요청 실패 (${response.status})`)
        }
        
        const data = await response.json()
        
        if (data.items && data.items.length > 0) {
          this.channelDetail = data.items[0]
          console.log('채널 상세 정보 로드 성공:', this.channelDetail.snippet.title)
          
          // 채널의 동영상 목록 가져오기
          await this.getChannelVideos(channelId)
          
          return this.channelDetail;
        } else {
          console.warn('채널 정보 없음:', data)
          throw new Error('채널을 찾을 수 없습니다')
        }
      } catch (error) {
        console.error('채널 상세 정보 가져오기 오류:', error)
        this.error = error.message
        this.channelDetail = null
        return null;
      } finally {
        this.loading = false
      }
    },
    
    // 채널의 동영상 목록 가져오기
    async getChannelVideos(channelId) {
      if (!channelId) return
      
      console.log('채널 비디오 목록 요청 시작:', channelId)
      
      try {
        const response = await fetch(
          `https://www.googleapis.com/youtube/v3/search?part=snippet&channelId=${channelId}&maxResults=12&order=date&type=video&key=${this.API_KEY}`
        )
        
        if (!response.ok) {
          const errorData = await response.json().catch(() => ({}))
          console.error('API 응답 오류:', errorData)
          throw new Error(`YouTube 채널 비디오 API 요청 실패 (${response.status})`)
        }
        
        const data = await response.json()
        
        if (data.items && data.items.length > 0) {
          this.channelVideos = data.items.map(item => ({
            id: { videoId: item.id.videoId },
            snippet: {
              title: item.snippet.title,
              description: item.snippet.description,
              thumbnails: item.snippet.thumbnails,
              publishedAt: item.snippet.publishedAt,
              channelTitle: item.snippet.channelTitle,
              channelId: item.snippet.channelId
            }
          }))
          console.log('채널 비디오 목록 로드 성공:', this.channelVideos.length)
        } else {
          console.log('채널 비디오 없음')
          this.channelVideos = []
        }
      } catch (error) {
        console.error('채널 비디오 목록 가져오기 오류:', error)
        this.channelVideos = []
      }
    }
  }
}) 