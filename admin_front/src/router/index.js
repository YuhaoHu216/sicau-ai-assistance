import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Login',
    component: () => import('../views/Login.vue')
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('../views/Dashboard.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/llm',
    name: 'LLM',
    component: () => import('../views/LLM.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/de',
    name: 'DigitalEmployee',
    component: () => import('../views/DigitalEmployee.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/function',
    name: 'FunctionCall',
    component: () => import('../views/FunctionCall.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/spider',
    name: 'Spider',
    component: () => import('../views/Spider.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/news',
    name: 'News',
    component: () => import('../views/News.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/users',
    name: 'Users',
    component: () => import('../views/Users.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/analysis',
    name: 'Analysis',
    component: () => import('../views/Analysis.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/data-screen',
    name: 'DataScreen',
    component: () => import('../views/DataScreen.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/safety',
    name: 'ContentSafety',
    component: () => import('../views/ContentSafety.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/chat',
    name: 'ChatManagement',
    component: () => import('../views/ChatManagement.vue'),
    meta: { requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  const user = JSON.parse(localStorage.getItem('user') || '{}')
  if (to.meta.requiresAuth && (!token || user.role !== 'admin')) {
    next('/')
  } else {
    next()
  }
})

export default router