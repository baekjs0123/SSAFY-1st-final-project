import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import DepositView from '../views/DepositView.vue'
import SavingView from '../views/SavingView.vue'
import CommodityCompareView from '../views/CommodityCompareView.vue'
import SearchVideoView from '../views/SearchVideoView.vue'
import VideoDetailView from '../views/VideoDetailView.vue'
import ChannelDetailView from '../views/ChannelDetailView.vue'
import FavoriteChannelsView from '../views/FavoriteChannelsView.vue'
import LaterView from '../views/LaterView.vue'
import BankSearchView from '../views/BankSearchView.vue'
import LoginView from '../views/LoginView.vue'
import RegisterView from '../views/RegisterView.vue'
import ProfileView from '../views/ProfileView.vue'
import ChangePasswordView from '../views/ChangePasswordView.vue'
import GoogleCallbackView from '../views/GoogleCallbackView.vue'
import EmailVerificationView from '../views/EmailVerificationView.vue'
import BoardListView from '../views/BoardListView.vue'
import BoardDetailView from '../views/BoardDetailView.vue'
import BoardFormView from '../views/BoardFormView.vue'
import StockRecommendationsView from '../views/StockRecommendationsView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/deposit',
      name: 'deposit',
      component: DepositView,
    },
    {
      path: '/deposit/:productCode',
      name: 'depositDetail',
      component: DepositView,
    },
    {
      path: '/saving',
      name: 'saving',
      component: SavingView,
    },
    {
      path: '/saving/:productCode',
      name: 'savingDetail',
      component: SavingView,
    },
    {
      path: '/commodity-compare',
      name: 'commodity-compare',
      component: CommodityCompareView,
    },
    {
      path: '/search',
      name: 'SearchVideo',
      component: SearchVideoView,
    },
    {
      path: '/video/:id',
      name: 'VideoDetail',
      component: VideoDetailView,
    },
    {
      path: '/channel/:id',
      name: 'ChannelDetail',
      component: ChannelDetailView,
    },
    {
      path: '/favorites',
      name: 'FavoriteChannels',
      component: FavoriteChannelsView,
    },
    {
      path: '/later',
      name: 'Later',
      component: LaterView,
    },
    {
      path: '/bank-search',
      name: 'BankSearch',
      component: BankSearchView,
    },
    {
      path: '/login',
      name: 'login',
      component: LoginView
    },
    {
      path: '/register',
      name: 'register',
      component: RegisterView
    },
    {
      path: '/profile',
      name: 'profile',
      component: ProfileView
    },
    {
      path: '/change-password',
      name: 'change-password',
      component: ChangePasswordView
    },
    {
      path: '/accounts/google/callback',
      name: 'google-callback',
      component: GoogleCallbackView
    },
    {
      path: '/email-verification',
      name: 'email-verification',
      component: EmailVerificationView
    },
    {
      path: '/board',
      name: 'BoardList',
      component: BoardListView
    },
    {
      path: '/board/create',
      name: 'BoardCreate',
      component: BoardFormView
    },
    {
      path: '/board/edit/:id',
      name: 'BoardEdit',
      component: BoardFormView
    },
    {
      path: '/board/:id',
      name: 'BoardDetail',
      component: BoardDetailView
    },
    {
      path: '/stock-recommendations',
      name: 'StockRecommendations',
      component: StockRecommendationsView,
      meta: { requiresAuth: true }
    }
  ],
})

export default router