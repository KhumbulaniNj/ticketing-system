<template>
  <aside class="w-56 bg-white border-r border-gray-200 flex flex-col">
    <div class="p-4 border-b border-gray-200">
      <router-link to="/" class="text-lg font-semibold text-primary-600" @click="closeIfMobile">Ticketing</router-link>
    </div>
    <nav class="flex-1 p-2 space-y-1">
      <template v-if="auth.isUser">
        <router-link to="/dashboard" class="nav-link" @click="closeIfMobile">Dashboard</router-link>
        <router-link to="/dashboard/tickets" class="nav-link" @click="closeIfMobile">My Tickets</router-link>
        <router-link to="/dashboard/tickets/create" class="nav-link" @click="closeIfMobile">New Ticket</router-link>
      </template>
      <template v-else-if="auth.isSupport">
        <router-link to="/support" class="nav-link" @click="closeIfMobile">Dashboard</router-link>
        <router-link to="/support/tickets" class="nav-link" @click="closeIfMobile">Assigned Tickets</router-link>
      </template>
      <template v-else-if="auth.isAdmin">
        <router-link to="/admin" class="nav-link" @click="closeIfMobile">Dashboard</router-link>
        <router-link to="/admin/tickets" class="nav-link" @click="closeIfMobile">All Tickets</router-link>
        <router-link to="/admin/users" class="nav-link" @click="closeIfMobile">Users</router-link>
        <router-link to="/admin/categories" class="nav-link" @click="closeIfMobile">Categories</router-link>
      </template>
    </nav>
    <div class="p-2 border-t border-gray-200">
      <span class="text-xs text-gray-500 block">{{ auth.user?.username }}</span>
      <span class="text-xs text-gray-400">{{ auth.user?.role }}</span>
    </div>
  </aside>
</template>

<script setup>
import { useAuthStore } from '../stores/auth'
import { useUIStore } from '../stores/ui'

const auth = useAuthStore()
const ui = useUIStore()

function closeIfMobile() {
  ui.setSidebarOpen(false)
}
</script>

<style scoped>
.nav-link {
  @apply block px-3 py-2 rounded-md text-sm text-gray-700 hover:bg-gray-100 hover:text-gray-900;
}
.nav-link.router-link-active {
  @apply bg-primary-50 text-primary-700 font-medium;
}
</style>
