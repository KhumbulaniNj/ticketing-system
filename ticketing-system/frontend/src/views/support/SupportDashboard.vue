<template>
  <div>
    <h1 class="text-2xl font-bold text-gray-900 mb-6">Support dashboard</h1>
    <div v-if="loading" class="flex justify-center py-12">
      <LoadingSpinner />
    </div>
    <div v-else class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
      <div class="bg-white rounded-lg shadow p-4 border border-gray-200">
        <p class="text-sm text-gray-500">Assigned tickets</p>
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
      <router-link to="/support/tickets" class="text-primary-600 hover:text-primary-700">View assigned tickets →</router-link>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import LoadingSpinner from '../../components/LoadingSpinner.vue'
import { getDashboardSupport } from '../../api/tickets'

const loading = ref(true)
const stats = ref(null)

onMounted(async () => {
  try {
    const { data } = await getDashboardSupport()
    stats.value = data
  } catch {
    stats.value = { total: 0, open: 0, in_progress: 0, resolved: 0 }
  } finally {
    loading.value = false
  }
})
</script>
