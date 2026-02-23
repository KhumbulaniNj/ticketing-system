<template>
  <div>
    <div class="flex flex-wrap gap-2 items-center justify-between mb-6">
      <h1 class="text-2xl font-bold text-gray-900">My tickets</h1>
      <router-link
        to="/dashboard/tickets/create"
        class="inline-flex items-center px-4 py-2 rounded-lg bg-primary-600 text-white text-sm font-medium hover:bg-primary-700"
      >
        New ticket
      </router-link>
    </div>
    <div class="mb-4 flex flex-wrap gap-2">
      <select
        v-model="filters.status"
        class="rounded-lg border border-gray-300 bg-white text-gray-900 px-3 py-2 text-sm"
        @change="fetch"
      >
        <option value="">All statuses</option>
        <option value="Open">Open</option>
        <option value="In Progress">In Progress</option>
        <option value="Resolved">Resolved</option>
      </select>
      <select
        v-model="filters.priority"
        class="rounded-lg border border-gray-300 bg-white text-gray-900 px-3 py-2 text-sm"
        @change="fetch"
      >
        <option value="">All priorities</option>
        <option value="Low">Low</option>
        <option value="Medium">Medium</option>
        <option value="High">High</option>
      </select>
    </div>
    <div v-if="ticketsStore.loading" class="flex justify-center py-12">
      <LoadingSpinner />
    </div>
    <div v-else-if="!ticketsStore.list.results?.length" class="bg-white rounded-lg shadow border border-gray-200 p-8 text-center text-gray-500">
      No tickets yet. <router-link to="/dashboard/tickets/create" class="text-primary-600">Create one</router-link>.
    </div>
    <div v-else class="bg-white rounded-lg shadow border border-gray-200 overflow-hidden">
      <ul class="divide-y divide-gray-200">
        <li
          v-for="t in ticketsStore.list.results"
          :key="t.id"
          class="hover:bg-gray-50"
        >
          <router-link :to="ticketLink(t.id)" class="block px-4 py-3 sm:px-6">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <span class="font-medium text-gray-900">{{ t.title }}</span>
              <div class="flex gap-2">
                <StatusBadge :status="t.status" />
                <PriorityBadge :priority="t.priority" />
              </div>
            </div>
            <p class="mt-1 text-sm text-gray-500">{{ formatDate(t.created_at) }}</p>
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
import LoadingSpinner from '../../components/LoadingSpinner.vue'
import StatusBadge from '../../components/StatusBadge.vue'
import PriorityBadge from '../../components/PriorityBadge.vue'
import Pagination from '../../components/Pagination.vue'
import { format } from 'date-fns'

const ticketsStore = useTicketsStore()
const page = ref(1)
const filters = reactive({ status: '', priority: '' })

const totalPages = computed(() => {
  const total = ticketsStore.list.count || 0
  const size = 20
  return Math.max(1, Math.ceil(total / size))
})

function ticketLink(id) {
  return `/dashboard/tickets/${id}`
}

function formatDate(d) {
  if (!d) return ''
  return format(new Date(d), 'MMM d, yyyy')
}

async function fetch() {
  const params = { page: page.value }
  if (filters.status) params.status = filters.status
  if (filters.priority) params.priority = filters.priority
  await ticketsStore.fetchTickets(params)
}

function goToPage(p) {
  page.value = p
  fetch()
}

onMounted(() => fetch())
</script>
