import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/store/auth'

import Home from '../pages/Home.vue'
import Login from '../pages/Login.vue'
import Register from '../pages/Register.vue'
import ForgotPassword from '../pages/ForgotPassword.vue'
import ResetPassword from '../pages/ResetPassword.vue'

// Lazy load dashboards
const UserDashboard = () => import('../pages/UserDashboard.vue')
const AdminDashboard = () => import('../pages/AdminDashboard.vue')

const routes = [
    { path: '/', name: 'Home', component: Home },
    { path: '/login', name: 'Login', component: Login },
    { path: '/register', name: 'Register', component: Register },
    { path: '/forgot-password', name: 'ForgotPassword', component: ForgotPassword },
    { path: '/reset-password', name: 'ResetPassword', component: ResetPassword },

    // 👤 Authenticated routes
    { path: '/user/dashboard', name: 'UserDashboard', component: UserDashboard, meta: { requiresAuth: true, role: 'user' } },
    { path: '/admin/dashboard', name: 'AdminDashboard', component: AdminDashboard, meta: { requiresAuth: true, role: 'admin' } },
    { path: '/user/book', name: 'BookParking', component: () => import('../pages/BookParking.vue'), meta: { requiresAuth: true, role: 'user' } },
    {
    path: '/summary',
    name: 'Summary',
    component: () => import('@/pages/Summary.vue'),
    meta: { requiresAuth: true, role: 'user' } },
    {
    path: '/user/profile',
    name: 'UserProfile',
    component: () => import('@/pages/UserProfile.vue'),
    meta: { requiresAuth: true, role: 'user' }},
    {
    path: '/admin/lots',
    name: 'LotManagement',
    component: () => import('@/pages/LotManagement.vue'),
    meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/admin/lots/:id/spots',
      name: 'LotSpots',
      component: () => import('@/pages/LotSpots.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
    path: '/admin/spots/:spotId',
    name: 'SpotDetail',
    component: () => import('@/pages/SpotDetail.vue'),
    meta: { requiresAuth: true, role: 'admin' }
    },
    {
    path: '/admin/users',
    name: 'UserManagement',
    component: () => import('@/pages/UserManagement.vue'),
    meta: { requiresAuth: true, role: 'admin' }
    },
    {
    path: '/admin/summary',
    name: 'AdminSummary',
    component: () => import('@/pages/AdminSummary.vue'),
    meta: { requiresAuth: true, role: 'admin' }
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/pages/NotFound.vue')
  }
  // Add more routes as needed
]

const router = createRouter({
    history: createWebHistory(),
    routes
})

// Optional: Global route guard (to protect dashboard routes)
router.beforeEach((to, from, next) => {
  const auth = useAuthStore()
    if (to.meta.requiresAuth && !auth.isAuthenticated)
        return next({ name: 'Login', query: { redirect: to.fullPath } })
    if (to.meta.role && auth.userRole !== to.meta.role)
        return next({ name: 'Home' })
    next()
})

export default router
