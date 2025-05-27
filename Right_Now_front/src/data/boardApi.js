import axios from 'axios'

const API_URL = 'http://127.0.0.1:8000'

// axios 인터셉터 설정
const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  }
})

// 요청 인터셉터: JWT 토큰 자동 추가
api.interceptors.request.use(
  config => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 응답 인터셉터: 토큰 만료 시 갱신
api.interceptors.response.use(
  response => response,
  async error => {
    const originalRequest = error.config
    
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true
      
      try {
        const refreshToken = localStorage.getItem('refresh_token')
        const response = await axios.post(`${API_URL}/accounts/token/refresh/`, {
          refresh: refreshToken
        })
        
        const newToken = response.data.access
        localStorage.setItem('access_token', newToken)
        
        // 실패한 요청을 새 토큰으로 재시도
        originalRequest.headers.Authorization = `Bearer ${newToken}`
        return api(originalRequest)
      } catch (refreshError) {
        // 리프레시 토큰도 만료된 경우 로그아웃
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        window.location.href = '/login'
        return Promise.reject(refreshError)
      }
    }
    
    return Promise.reject(error)
  }
)

// 게시판 API
export const boardApi = {
  // 게시글 목록 조회
  getBoards(params = {}) {
    return api.get('/crud/boards/', { params })
  },

  // 게시글 상세 조회
  getBoard(id) {
    return api.get(`/crud/boards/${id}/`)
  },

  // 게시글 작성
  createBoard(data) {
    return api.post('/crud/boards/', data)
  },

  // 게시글 수정
  updateBoard(id, data) {
    return api.put(`/crud/boards/${id}/`, data)
  },

  // 게시글 삭제
  deleteBoard(id) {
    return api.delete(`/crud/boards/${id}/`)
  },

  // 게시글 좋아요/싫어요
  likeBoard(id, data) {
    return api.post(`/crud/boards/${id}/like/`, data)
  },

  // 카테고리 목록 조회
  getCategories() {
    return api.get('/crud/boards/categories/')
  },

  // 내가 작성한 게시글
  getMyPosts() {
    return api.get('/crud/boards/my_posts/')
  }
}

// 댓글 API
export const commentApi = {
  // 댓글 목록 조회 (특정 게시글)
  getComments(boardId) {
    return api.get('/crud/comments/', { params: { board: boardId } })
  },

  // 댓글 작성
  createComment(data) {
    return api.post('/crud/comments/', data)
  },

  // 댓글 수정
  updateComment(id, data) {
    return api.put(`/crud/comments/${id}/`, data)
  },

  // 댓글 삭제
  deleteComment(id) {
    return api.delete(`/crud/comments/${id}/`)
  },

  // 댓글 좋아요/싫어요
  likeComment(id, data) {
    return api.post(`/crud/comments/${id}/like/`, data)
  },

  // 답글 작성
  createReply(commentId, data) {
    return api.post(`/crud/comments/${commentId}/reply/`, data)
  },

  // 내가 작성한 댓글
  getMyComments() {
    return api.get('/crud/comments/my_comments/')
  }
} 