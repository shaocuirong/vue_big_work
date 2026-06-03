import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  {
    path: '/',
    component: () => import('@/views/HomePage.vue'),
    meta: { title: '知识星图首页' },
  },
  {
    path: '/papers',
    name: 'PaperSquare',
    component: () => import('@/views/PaperSquare.vue'),
    meta: { title: '论文广场' },
  },
  {
    path: '/papers/new',
    name: 'PaperCreate',
    component: () => import('@/views/PaperForm.vue'),
    meta: { title: '提交论文', mode: 'create', requiresAuth: true },
  },
  {
    path: '/papers/:id',
    name: 'PaperDetail',
    component: () => import('@/views/PaperDetail.vue'),
    meta: { title: '论文详情' },
  },
  {
    path: '/papers/:id/edit',
    name: 'PaperEdit',
    component: () => import('@/views/PaperForm.vue'),
    meta: { title: '编辑论文', mode: 'edit', requiresAuth: true },
  },
  {
    path: '/knowledge',
    name: 'KnowledgeBase',
    component: () => import('@/views/KnowledgeBase.vue'),
    meta: { title: '学科基础知识' },
  },
  {
    path: '/stats',
    name: 'Stats',
    component: () => import('@/views/StatsPage.vue'),
    meta: { title: '学科分布统计' },
  },
  {
    path: '/mylib',
    name: 'PersonalLib',
    component: () => import('@/views/PersonalLib.vue'),
    meta: { title: '个人知识库', requiresAuth: true },
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/LoginPage.vue'),
    meta: { title: '登录' },
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/RegisterPage.vue'),
    meta: { title: '注册' },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, from, next) => {
  document.title = to.meta.title || '知识星图'

  if (to.meta.requiresAuth) {
    // Import inside guard to avoid circular dependency
    const authStore = useAuthStore()
    if (!authStore.isAuthenticated) {
      next('/login')
      return
    }
  }

  next()
})

export default router
