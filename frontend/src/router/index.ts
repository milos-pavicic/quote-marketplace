import { createRouter, createWebHistory } from 'vue-router'

import { useAuthStore } from '../stores/auth'
import { resolveRoute, type RouteRole } from './guard'

declare module 'vue-router' {
  interface RouteMeta {
    role?: RouteRole
  }
}

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/login' }, // the guard sends logged-in users on to their home
    { path: '/login', component: () => import('../views/LoginView.vue'), meta: { role: 'guest' } },
    { path: '/register', component: () => import('../views/RegisterView.vue'), meta: { role: 'guest' } },
    { path: '/projects', component: () => import('../views/ProjectListView.vue'), meta: { role: 'homeowner' } },
    {
      path: '/projects/new',
      component: () => import('../views/ProjectCreateView.vue'),
      meta: { role: 'homeowner' },
    },
    {
      path: '/projects/:id(\\d+)',
      component: () => import('../views/ProjectDetailView.vue'),
      props: (route) => ({ id: Number(route.params.id) }),
      meta: { role: 'homeowner' },
    },
    { path: '/marketplace', component: () => import('../views/MarketplaceView.vue'), meta: { role: 'installer' } },
    {
      path: '/marketplace/:id(\\d+)',
      component: () => import('../views/MarketplaceProjectView.vue'),
      props: (route) => ({ id: Number(route.params.id) }),
      meta: { role: 'installer' },
    },
    { path: '/quotes', component: () => import('../views/MyQuotesView.vue'), meta: { role: 'installer' } },
    // No role: anyone, logged in or not, sees it.
    { path: '/:pathMatch(.*)*', component: () => import('../views/NotFoundView.vue') },
  ],
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (!auth.loaded) await auth.fetchMe()
  return resolveRoute(to.meta, auth.user)
})
