<template>
  <div>
    <h1 class="text-2xl font-bold text-gray-900 mb-6">Admin dashboard</h1>
    <div v-if="loading" class="flex justify-center py-12">
      <LoadingSpinner />
    </div>
    <div v-else class="space-y-6">
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div class="bg-white rounded-lg shadow p-4 border border-gray-200">
          <p class="text-sm text-gray-500">Total tickets</p>
          <p class="text-2xl font-semibold text-gray-900">{{ stats?.total_tickets ?? 0 }}</p>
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
        <p class="text-sm text-gray-500">Unassigned tickets (open/in progress)</p>
        <p class="text-xl font-semibold text-gray-900">{{ stats?.unassigned_count ?? 0 }}</p>
      </div>
      <!-- Tickets by priority (User Story: Admin Dashboard) -->
      <div v-if="stats?.by_priority" class="bg-white rounded-lg shadow border border-gray-200 p-4">
        <h2 class="text-lg font-semibold text-gray-900 mb-3">Tickets by priority</h2>
        <div class="grid grid-cols-3 gap-4">
          <div class="text-center p-2 rounded-lg bg-gray-50">
            <p class="text-xs text-gray-500 uppercase">Low</p>
            <p class="text-xl font-semibold text-gray-900">{{ stats.by_priority['Low'] ?? 0 }}</p>
          </div>
          <div class="text-center p-2 rounded-lg bg-gray-50">
            <p class="text-xs text-gray-500 uppercase">Medium</p>
            <p class="text-xl font-semibold text-gray-900">{{ stats.by_priority['Medium'] ?? 0 }}</p>
          </div>
          <div class="text-center p-2 rounded-lg bg-gray-50">
            <p class="text-xs text-gray-500 uppercase">High</p>
            <p class="text-xl font-semibold text-gray-900">{{ stats.by_priority['High'] ?? 0 }}</p>
          </div>
        </div>
      </div>
      <!-- Tickets by category (User Story: Admin Dashboard) -->
      <div v-if="stats?.by_category?.length" class="bg-white rounded-lg shadow border border-gray-200 overflow-hidden">
        <h2 class="text-lg font-semibold text-gray-900 p-4 border-b border-gray-200">Tickets by category</h2>
        <ul class="divide-y divide-gray-200">
          <li v-for="c in stats.by_category" :key="c.id ?? 'uncategorized'" class="px-4 py-3 flex justify-between items-center">
            <span class="text-gray-900">{{ c.name }}</span>
            <span class="font-semibold text-gray-700">{{ c.ticket_count }}</span>
          </li>
        </ul>
      </div>
      <div v-else-if="stats?.by_category && !stats.by_category.length" class="bg-white rounded-lg shadow border border-gray-200 p-4">
        <h2 class="text-lg font-semibold text-gray-900 mb-2">Tickets by category</h2>
        <p class="text-sm text-gray-500">No categories yet. Create categories and assign tickets to see breakdown.</p>
      </div>
      <div v-if="stats?.agent_workload?.length" class="bg-white rounded-lg shadow border border-gray-200 overflow-hidden">
        <h2 class="text-lg font-semibold text-gray-900 p-4 border-b border-gray-200">Agent workload</h2>
        <table class="min-w-full divide-y divide-gray-200">
          <thead class="bg-gray-50">
            <tr>
              <th class="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Agent</th>
              <th class="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Open</th>
              <th class="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">In progress</th>
              <th class="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Resolved</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-gray-200">
            <tr v-for="w in stats.agent_workload" :key="w.id">
              <td class="px-4 py-2 text-sm text-gray-900">{{ w.username }}</td>
              <td class="px-4 py-2 text-sm text-gray-600">{{ w.open_count }}</td>
              <td class="px-4 py-2 text-sm text-gray-600">{{ w.in_progress_count }}</td>
              <td class="px-4 py-2 text-sm text-gray-600">{{ w.resolved_count }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <div class="flex flex-wrap gap-2">
        <router-link to="/admin/tickets" class="text-primary-600 hover:text-primary-700">View all tickets →</router-link>
        <router-link to="/admin/users" class="text-primary-600 hover:text-primary-700">Manage users →</router-link>
        <router-link to="/admin/categories" class="text-primary-600 hover:text-primary-700">Manage categories →</router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import LoadingSpinner from '../../components/LoadingSpinner.vue'
import { getDashboardAdmin } from '../../api/tickets'

const loading = ref(true)
const stats = ref(null)

onMounted(async () => {
  try {
    const { data } = await getDashboardAdmin()
    stats.value = data
  } catch {
    stats.value = {}
  } finally {
    loading.value = false
  }
})
</script>
