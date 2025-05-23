import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import DepositView from '../views/DepositView.vue'
import SavingView from '../views/SavingView.vue'
import CommodityCompareView from '../views/CommodityCompareView.vue'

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
  ],
})

export default router