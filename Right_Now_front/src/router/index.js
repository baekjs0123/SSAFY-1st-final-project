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
      path: '/saving',
      name: 'saving',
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
  ],
})

export default router