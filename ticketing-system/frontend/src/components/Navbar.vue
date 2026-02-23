<template>
  <nav class="bg-white border-b border-gray-200 px-4 py-3 flex items-center justify-between">
    <div class="flex items-center gap-3">
      <button
        type="button"
        class="md:hidden p-2 -ml-2 rounded-lg text-gray-600 hover:bg-gray-100"
        aria-label="Open menu"
        @click="ui.toggleSidebar()"
      >
        <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16" />
        </svg>
      </button>
      <router-link to="/" class="text-xl font-semibold text-primary-600">Ticketing</router-link>
    </div>
    <div class="flex items-center gap-2 sm:gap-4">
      <template v-if="auth.user">
        <span class="text-sm text-gray-600 hidden sm:inline">{{ auth.user.username }}</span>
        <span class="text-xs px-2 py-1 rounded bg-gray-100 text-gray-700">{{ auth.user.role }}</span>
        <button
          type="button"
          class="text-sm text-gray-600 hover:text-gray-900"
          @click="handleLogout"
        >
          Logout
        </button>
      </template>
      <template v-else>
        <router-link to="/login" class="text-sm text-gray-600 hover:text-gray-900">Login</router-link>
        <router-link to="/register" class="text-sm text-primary-600 hover:text-primary-700">Register</router-link>
      </template>
    </div>
  </nav>
</template>

<script setup>
import { useAuthStore } from '../stores/auth'
import { useUIStore } from '../stores/ui'
import { useRouter } from 'vue-router'

const auth = useAuthStore()
const ui = useUIStore()
const router = useRouter()

async function handleLogout() {
  await auth.logout()
  router.push('/login')
}
</script>
