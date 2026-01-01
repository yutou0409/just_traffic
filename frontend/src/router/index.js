import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/store/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/',
    component: () => import('@/views/Layout.vue'),
    redirect: '/dashboard',
    meta: { requiresAuth: true },
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue'),
        meta: { title: '仪表盘', roles: ['admin', 'analyst', 'user', 'operator'] }
      },
      {
        path: 'data',
        name: 'DataManagement',
        component: () => import('@/views/DataManagement.vue'),
        meta: { title: '数据管理', roles: ['admin', 'analyst'] }
      },
      {
        path: 'ndvi',
        name: 'NDVIAnalysis',
        component: () => import('@/views/NDVIAnalysis.vue'),
        meta: { title: 'NDVI分析', roles: ['admin', 'analyst', 'user'] }
      },
      {
        path: 'mae',
        name: 'MAEModel',
        component: () => import('@/views/MAEModel.vue'),
        meta: { title: 'MAE模型', roles: ['admin', 'analyst'] }
      },
      {
        path: 'map',
        name: 'MapExplorer',
        component: () => import('@/views/MapExplorer.vue'),
        meta: { title: '地图探索', roles: ['admin', 'analyst', 'user'] }
      },
      {
        path: 'reports',
        name: 'Reports',
        component: () => import('@/views/Reports.vue'),
        meta: { title: '分析报告', roles: ['admin', 'analyst', 'user'] }
      },
      {
        path: 'monitor',
        name: 'SystemMonitor',
        component: () => import('@/views/SystemMonitor.vue'),
        meta: { title: '系统监控', roles: ['admin', 'operator'] }
      },
      {
        path: 'users',
        name: 'UserManagement',
        component: () => import('@/views/UserManagement.vue'),
        meta: { title: '用户管理', roles: ['admin'] }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  const token = localStorage.getItem('token')

  if (to.meta.requiresAuth !== false && !token) {
    next('/login')
  } else if (to.meta.roles && userStore.user) {
    if (to.meta.roles.includes(userStore.user.role)) {
      next()
    } else {
      next('/dashboard')
    }
  } else {
    next()
  }
})

export default router
