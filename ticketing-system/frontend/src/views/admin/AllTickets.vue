<template>
  <div>
    <h1 class="text-2xl font-bold text-gray-900 mb-6">All tickets</h1>
    <div class="mb-4 flex flex-wrap gap-2">
      <select v-model="filters.status" class="rounded-lg border border-gray-300 bg-white text-gray-900 px-3 py-2 text-sm" @change="fetch">
        <option value="">All statuses</option>
        <option value="Open">Open</option>
        <option value="In Progress">In Progress</option>
        <option value="Resolved">Resolved</option>
      </select>
      <select v-model="filters.priority" class="rounded-lg border border-gray-300 bg-white text-gray-900 px-3 py-2 text-sm" @change="fetch">
        <option value="">All priorities</option>
        <option value="Low">Low</option>
        <option value="Medium">Medium</option>
        <option value="High">High</option>
      </select>
      <select v-model="filters.category" class="rounded-lg border border-gray-300 bg-white text-gray-900 px-3 py-2 text-sm" @change="fetch">
        <option value="">All categories</option>
        <option v-for="c in (categoriesStore.categories ?? [])" :key="c.id" :value="c.id">{{ c.name }}</option>
      </select>
      <select v-model="filters.assigned_to" class="rounded-lg border border-gray-300 bg-white text-gray-900 px-3 py-2 text-sm" @change="fetch">
        <option value="">All agents</option>
        <option v-for="u in supportAgents" :key="u.id" :value="u.id">{{ u.username }}</option>
      </select>
    </div>
    <div v-if="loadError" class="bg-red-50 border border-red-200 rounded-lg p-4 text-red-700 text-sm mb-4">
      {{ loadError }}
    </div>
    <div v-if="ticketsStore.loading" class="flex justify-center py-12">
      <LoadingSpinner />
    </div>
    <div v-else-if="!ticketsStore.list.results?.length" class="bg-white rounded-lg shadow border border-gray-200 p-8 text-center text-gray-500">
      {{ loadError ? 'Try refreshing the page.' : 'No tickets match the filters.' }}
    </div>
    <div v-else class="bg-white rounded-lg shadow border border-gray-200 overflow-hidden">
      <ul class="divide-y divide-gray-200">
        <li
          v-for="t in (ticketsStore.list.results ?? [])"
          :key="t.id"
          class="hover:bg-gray-50"
        >
          <router-link :to="`/admin/tickets/${t.id}`" class="block px-4 py-3 sm:px-6">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <span class="font-medium text-gray-900">{{ t.title }}</span>
              <div class="flex gap-2">
                <StatusBadge :status="t.status" />
                <PriorityBadge :priority="t.priority" />
              </div>
            </div>
            <p class="mt-1 text-sm text-gray-500">
              {{ formatDate(t.created_at) }}
              <span v-if="t.assigned_to_detail"> · {{ t.assigned_to_detail.username }}</span>
              <span v-if="t.category_name"> · {{ t.category_name }}</span>
            </p>
          </router-link>
        </li>
      </ul>
      <Pagination
        v-if="ticketsStore.list.count > 0"
        :current-page="page"
        :total-pages="totalPages"
        @update:page="goToPage"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useTicketsStore } from '../../stores/tickets'
import { useCategoriesStore } from '../../stores/categories'
import { useUsersStore } from '../../stores/users'
import LoadingSpinner from '../../components/LoadingSpinner.vue'
import StatusBadge from '../../components/StatusBadge.vue'
import PriorityBadge from '../../components/PriorityBadge.vue'
import Pagination from '../../components/Pagination.vue'
import { format } from 'date-fns'

const ticketsStore = useTicketsStore()
const categoriesStore = useCategoriesStore()
const usersStore = useUsersStore()
const page = ref(1)
const filters = reactive({ status: '', priority: '', category: '', assigned_to: '' })
const loadError = ref('')

const supportAgents = computed(() => (usersStore.users ?? []).filter((u) => u.role === 'Support'))
const totalPages = computed(() => Math.max(1, Math.ceil((ticketsStore.list.count || 0) / 20)))

function formatDate(d) {
  if (!d) return ''
  return format(new Date(d), 'MMM d, yyyy')
}

async function fetch() {
  loadError.value = ''
  const params = { page: page.value }
  if (filters.status) params.status = filters.status
  if (filters.priority) params.priority = filters.priority
  if (filters.category) params.category = filters.category
  if (filters.assigned_to) params.assigned_to = filters.assigned_to
  try {
    await ticketsStore.fetchTickets(params)
  } catch (e) {
    loadError.value = e.response?.data?.detail ?? e.message ?? 'Failed to load tickets.'
  }
}

function goToPage(p) {
  page.value = p
  fetch()
}

onMounted(async () => {
  loadError.value = ''
  try {
    await Promise.all([
      categoriesStore.fetchCategories(),
      usersStore.fetchUsers({ role: 'Support' }),
    ])
    await fetch()
  } catch (e) {
    loadError.value = e.response?.data?.detail ?? e.message ?? 'Failed to load. Check that you are logged in as Admin.'
  }
})
</script>
