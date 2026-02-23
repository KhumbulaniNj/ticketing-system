import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      redirect: () => {
        const auth = useAuthStore()
        if (!auth.isAuthenticated) return '/login'
        if (auth.isAdmin) return '/admin'
        if (auth.isSupport) return '/support'
        return '/dashboard'
      },
    },
    {
      path: '/login',
      name: 'Login',
      component: () => import('../views/auth/Login.vue'),
      meta: { guest: true },
    },
    {
      path: '/register',
      name: 'Register',
      component: () => import('../views/auth/Register.vue'),
      meta: { guest: true },
    },
    {
      path: '/dashboard',
      component: () => import('../layouts/DashboardLayout.vue'),
      meta: { requiresAuth: true, role: 'User' },
      children: [
        { path: '', name: 'UserDashboard', component: () => import('../views/user/UserDashboard.vue') },
        { path: 'tickets', name: 'MyTickets', component: () => import('../views/user/MyTickets.vue') },
        { path: 'tickets/create', name: 'CreateTicket', component: () => import('../views/user/TicketForm.vue') },
        { path: 'tickets/:id', name: 'UserTicketDetail', component: () => import('../views/shared/TicketDetail.vue'), props: true },
      ],
    },
    {
      path: '/support',
      component: () => import('../layouts/DashboardLayout.vue'),
      meta: { requiresAuth: true, role: 'Support' },
      children: [
        { path: '', name: 'SupportDashboard', component: () => import('../views/support/SupportDashboard.vue') },
        { path: 'tickets', name: 'AssignedTickets', component: () => import('../views/support/AssignedTickets.vue') },
        { path: 'tickets/:id', name: 'SupportTicketDetail', component: () => import('../views/shared/TicketDetail.vue'), props: true },
      ],
    },
    {
      path: '/admin',
      component: () => import('../layouts/DashboardLayout.vue'),
      meta: { requiresAuth: true, role: 'Admin' },
      children: [
        { path: '', name: 'AdminDashboard', component: () => import('../views/admin/AdminDashboard.vue') },
        { path: 'tickets', name: 'AllTickets', component: () => import('../views/admin/AllTickets.vue') },
        { path: 'tickets/:id', name: 'AdminTicketDetail', component: () => import('../views/shared/TicketDetail.vue'), props: true },
        { path: 'users', name: 'UserManagement', component: () => import('../views/admin/UserManagement.vue') },
        { path: 'categories', name: 'CategoryManagement', component: () => import('../views/admin/CategoryManagement.vue') },
      ],
    },
    {
      path: '/:pathMatch(.*)*',
      name: 'NotFound',
      component: () => import('../views/NotFound.vue'),
    },
  ],
})

router.beforeEach(async (to, from, next) => {
  const auth = useAuthStore()
  if (!auth.initialized) {
    await auth.init()
  }
  if (to.meta.guest && auth.isAuthenticated) {
    if (auth.isAdmin) return next('/admin')
    if (auth.isSupport) return next('/support')
    return next('/dashboard')
  }
  if (to.meta.requiresAuth && !auth.isAuthenticated) {
    return next({ name: 'Login', query: { redirect: to.fullPath } })
  }
  if (to.meta.role && auth.user?.role !== to.meta.role) {
    if (auth.isAdmin) return next('/admin')
    if (auth.isSupport) return next('/support')
    if (auth.isUser) return next('/dashboard')
    return next('/login')
  }
  next()
})

export default router
