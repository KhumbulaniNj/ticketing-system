<template>
  <div>
    <h1 class="text-2xl font-bold text-gray-900 mb-6">Dashboard</h1>
    <div v-if="loading" class="flex flex-col items-center gap-4 py-12">
      <LoadingSpinner />
      <p class="text-sm text-gray-500">Loading your tickets…</p>
    </div>
    <div v-else class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
      <div class="bg-white rounded-lg shadow p-4 border border-gray-200">
        <p class="text-sm text-gray-500">Total tickets</p>
        <p class="text-2xl font-semibold text-gray-900">{{ stats?.total ?? 0 }}</p>
      </div>
      <div class="bg-white rounded-lg shadow p-4 border border-gray-200">
        <p class="text-sm text-gray-500">Open</p>
        <p class="text-2xl font-semibold text-blue-600">{{ stats?.open ?? 0 }}</p>
      </div>
      <div class="bg-white rounded-lg shadow p-4 border border-gray-200">
        <p class="text-sm text-gray-500">In progress</p>
        <p class="text-2xl font-semibold text-amber-600">{{ stats?.in_progress ?? 0 }}</p>
      </div>
      <div class="bg-white rounded-lg shadow p-4 border border-gray-200">
        <p class="text-sm text-gray-500">Resolved</p>
        <p class="text-2xl font-semibold text-green-600">{{ stats?.resolved ?? 0 }}</p>
      </div>
    </div>
    <div class="bg-white rounded-lg shadow border border-gray-200 p-4">
      <div class="flex flex-wrap gap-2 items-center justify-between mb-4">
        <h2 class="text-lg font-semibold text-gray-900">Quick actions</h2>
        <router-link
          to="/dashboard/tickets/create"
          class="inline-flex items-center px-4 py-2 rounded-lg bg-primary-600 text-white text-sm font-medium hover:bg-primary-700"
        >
          New ticket
        </router-link>
      </div>
      <router-link to="/dashboard/tickets" class="text-primary-600 hover:text-primary-700">View all my tickets →</router-link>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import LoadingSpinner from '../../components/LoadingSpinner.vue'
import { useTicketsStore } from '../../stores/tickets'
import { getDashboardUser } from '../../api/tickets'

const ticketsStore = useTicketsStore()
const loading = ref(true)
const stats = ref(null)

onMounted(async () => {
  const fallback = { total: 0, open: 0, in_progress: 0, resolved: 0 }
  const timeout = setTimeout(() => {
    if (loading.value) {
      stats.value = fallback
      loading.value = false
    }
  }, 8000)
  try {
    const { data } = await getDashboardUser()
    stats.value = data
  } catch {
    stats.value = fallback
  } finally {
    clearTimeout(timeout)
    loading.value = false
  }
})
</script>
