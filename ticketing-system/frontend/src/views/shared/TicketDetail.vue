<template>
  <div>
    <div class="mb-4">
      <router-link :to="backLink" class="text-primary-600 hover:text-primary-700 text-sm">← Back</router-link>
    </div>
    <div v-if="loading" class="flex justify-center py-12">
      <LoadingSpinner />
    </div>
    <div v-else-if="!ticket" class="bg-white rounded-lg shadow border border-gray-200 p-8 text-center text-gray-500">
      Ticket not found.
    </div>
    <div v-else class="space-y-6">
      <div class="bg-white rounded-lg shadow border border-gray-200 p-6">
        <div class="flex flex-wrap gap-2 items-start justify-between mb-4">
          <h1 class="text-2xl font-bold text-gray-900">{{ ticket.title }}</h1>
          <div class="flex flex-wrap gap-2 items-center">
            <StatusBadge :status="ticket.status" />
            <PriorityBadge :priority="ticket.priority" />
            <template v-if="canEdit">
              <button
                type="button"
                class="px-3 py-1.5 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-100"
                @click="editMode = true"
              >
                Edit
              </button>
            </template>
            <template v-if="canDelete">
              <button
                type="button"
                class="px-3 py-1.5 rounded-lg border border-red-300 text-sm text-red-700 hover:bg-red-50"
                @click="showDeleteConfirm = true"
              >
                Delete
              </button>
            </template>
          </div>
        </div>
        <!-- Edit form -->
        <form v-if="editMode" class="space-y-4 mb-4" @submit.prevent="onSaveEdit">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">Title</label>
            <input v-model="editForm.title" type="text" required class="w-full rounded-lg border border-gray-300 bg-white text-gray-900 px-3 py-2" />
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">Description</label>
            <textarea v-model="editForm.description" rows="4" required class="w-full rounded-lg border border-gray-300 bg-white text-gray-900 px-3 py-2"></textarea>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">Priority</label>
            <select v-model="editForm.priority" class="rounded-lg border border-gray-300 bg-white text-gray-900 px-3 py-2">
              <option value="Low">Low</option>
              <option value="Medium">Medium</option>
              <option value="High">High</option>
            </select>
          </div>
          <div class="flex gap-2">
            <button type="submit" class="px-4 py-2 rounded-lg bg-primary-600 text-white text-sm hover:bg-primary-700 disabled:opacity-50" :disabled="editSaving">Save</button>
            <button type="button" class="px-4 py-2 rounded-lg border border-gray-300 text-gray-700 text-sm hover:bg-gray-100" @click="cancelEdit">Cancel</button>
          </div>
        </form>
        <template v-else>
          <p class="text-gray-600 whitespace-pre-wrap">{{ ticket.description }}</p>
          <dl class="mt-4 grid grid-cols-1 sm:grid-cols-2 gap-2 text-sm">
            <div><dt class="text-gray-500">Created</dt><dd class="text-gray-900">{{ formatDate(ticket.created_at) }}</dd></div>
            <div><dt class="text-gray-500">Created by</dt><dd class="text-gray-900">{{ ticket.created_by_detail?.username }}</dd></div>
            <div v-if="ticket.category_name"><dt class="text-gray-500">Category</dt><dd class="text-gray-900">{{ ticket.category_name }}</dd></div>
            <div v-if="ticket.assigned_to_detail"><dt class="text-gray-500">Assigned to</dt><dd class="text-gray-900">{{ ticket.assigned_to_detail.username }}</dd></div>
            <div v-if="ticket.resolved_at"><dt class="text-gray-500">Resolved</dt><dd class="text-gray-900">{{ formatDate(ticket.resolved_at) }}</dd></div>
          </dl>
        </template>
      </div>

      <!-- Delete confirm modal -->
      <div v-if="showDeleteConfirm" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50" @click.self="showDeleteConfirm = false">
        <div class="bg-white rounded-xl shadow-xl p-6 max-w-sm w-full border border-gray-200">
          <h3 class="text-lg font-semibold text-gray-900 mb-2">Delete ticket?</h3>
          <p class="text-gray-600 text-sm mb-4">This cannot be undone.</p>
          <div class="flex gap-2 justify-end">
            <button type="button" class="px-4 py-2 rounded-lg border border-gray-300 text-gray-700 text-sm hover:bg-gray-100" @click="showDeleteConfirm = false">Cancel</button>
            <button type="button" class="px-4 py-2 rounded-lg bg-red-600 text-white text-sm hover:bg-red-700 disabled:opacity-50" :disabled="deleteSaving" @click="onConfirmDelete">Delete</button>
          </div>
        </div>
      </div>

      <!-- Status update (Support & Admin) -->
      <div v-if="canUpdateStatus" class="bg-white rounded-lg shadow border border-gray-200 p-4">
        <h2 class="text-lg font-semibold text-gray-900 mb-2">Update status</h2>
        <div class="flex flex-wrap gap-2 items-center">
          <select
            v-model="statusUpdate"
            class="rounded-lg border border-gray-300 bg-white text-gray-900 px-3 py-2"
            @change="onStatusChange"
          >
            <option value="Open">Open</option>
            <option value="In Progress">In Progress</option>
            <option value="Resolved">Resolved</option>
          </select>
          <span v-if="statusSaving" class="text-sm text-gray-500">Saving...</span>
        </div>
      </div>

      <!-- Assign (Admin only) -->
      <div v-if="auth.isAdmin" class="bg-white rounded-lg shadow border border-gray-200 p-4">
        <h2 class="text-lg font-semibold text-gray-900 mb-2">Assign to support</h2>
        <div class="flex flex-wrap gap-2 items-center">
          <select v-model="assignToId" class="rounded-lg border border-gray-300 bg-white text-gray-900 px-3 py-2">
            <option value="">-- Unassigned --</option>
            <option v-for="u in supportAgents" :key="u.id" :value="u.id">{{ u.username }}</option>
          </select>
          <button
            type="button"
            class="px-4 py-2 rounded-lg bg-primary-600 text-white text-sm hover:bg-primary-700 disabled:opacity-50"
            :disabled="assignSaving || !assignToId"
            @click="onAssign"
          >
            {{ assignSaving ? 'Saving...' : 'Assign' }}
          </button>
        </div>
      </div>

      <!-- Category (Admin only) -->
      <div v-if="auth.isAdmin && categories.length" class="bg-white rounded-lg shadow border border-gray-200 p-4">
        <h2 class="text-lg font-semibold text-gray-900 mb-2">Category</h2>
        <div class="flex flex-wrap gap-2 items-center">
          <select v-model="categoryId" class="rounded-lg border border-gray-300 bg-white text-gray-900 px-3 py-2">
            <option :value="null">-- None --</option>
            <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
          </select>
          <button
            type="button"
            class="px-4 py-2 rounded-lg bg-primary-600 text-white text-sm hover:bg-primary-700 disabled:opacity-50"
            :disabled="categorySaving"
            @click="onCategoryChange"
          >
            {{ categorySaving ? 'Saving...' : 'Update' }}
          </button>
        </div>
      </div>

      <!-- History -->
      <div class="bg-white rounded-lg shadow border border-gray-200 p-4">
        <h2 class="text-lg font-semibold text-gray-900 mb-2">History</h2>
        <ul v-if="history.length" class="space-y-2 text-sm">
          <li v-for="h in history" :key="h.id" class="flex gap-2">
            <span class="text-gray-500 shrink-0">{{ formatDate(h.timestamp) }}</span>
            <span class="text-gray-700">{{ h.user_username }} — {{ h.action }}</span>
            <span v-if="h.old_value || h.new_value" class="text-gray-500">({{ h.old_value }} → {{ h.new_value }})</span>
          </li>
        </ul>
        <p v-else class="text-gray-500">No history yet.</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useToast } from 'vue-toastification'
import { useAuthStore } from '../../stores/auth'
import { useTicketsStore } from '../../stores/tickets'
import { useCategoriesStore } from '../../stores/categories'
import { useUsersStore } from '../../stores/users'
import LoadingSpinner from '../../components/LoadingSpinner.vue'
import StatusBadge from '../../components/StatusBadge.vue'
import PriorityBadge from '../../components/PriorityBadge.vue'
import { format } from 'date-fns'

const props = defineProps({ id: { type: [String, Number], required: true } })

const route = useRoute()
const router = useRouter()
const toast = useToast()
const auth = useAuthStore()
const ticketsStore = useTicketsStore()
const categoriesStore = useCategoriesStore()
const usersStore = useUsersStore()

const loading = ref(true)
const statusUpdate = ref('')
const statusSaving = ref(false)
const assignToId = ref(null)
const assignSaving = ref(false)
const categoryId = ref(null)
const categorySaving = ref(false)
const editMode = ref(false)
const editForm = ref({ title: '', description: '', priority: 'Medium' })
const editSaving = ref(false)
const showDeleteConfirm = ref(false)
const deleteSaving = ref(false)

const ticket = computed(() => ticketsStore.currentTicket)
const history = computed(() => ticketsStore.history)

const backLink = computed(() => {
  if (auth.isAdmin) return '/admin/tickets'
  if (auth.isSupport) return '/support/tickets'
  return '/dashboard/tickets'
})

const canUpdateStatus = computed(() => auth.isAdmin || (auth.isSupport && ticket.value?.assigned_to === auth.user?.id))

const canEdit = computed(() => {
  if (!ticket.value) return false
  if (auth.isAdmin) return true
  if (auth.isUser && ticket.value.created_by === auth.user?.id && ticket.value.status === 'Open') return true
  return false
})

const canDelete = computed(() => {
  if (!ticket.value) return false
  if (auth.isAdmin) return true
  if (auth.isUser && ticket.value.created_by === auth.user?.id && ticket.value.status === 'Open') return true
  return false
})

const supportAgents = computed(() => usersStore.users.filter((u) => u.role === 'Support' && u.is_active))
const categories = computed(() => categoriesStore.categories)

async function load() {
  loading.value = true
  editMode.value = false
  showDeleteConfirm.value = false
  ticketsStore.clearCurrent()
  try {
    await ticketsStore.fetchTicket(Number(props.id))
    await ticketsStore.fetchHistory(Number(props.id))
    statusUpdate.value = ticketsStore.currentTicket?.status ?? ''
    assignToId.value = ticketsStore.currentTicket?.assigned_to ?? null
    categoryId.value = ticketsStore.currentTicket?.category ?? null
    editForm.value = {
      title: ticketsStore.currentTicket?.title ?? '',
      description: ticketsStore.currentTicket?.description ?? '',
      priority: ticketsStore.currentTicket?.priority ?? 'Medium',
    }
    if (auth.isAdmin) {
      await usersStore.fetchUsers({ role: 'Support' })
      await categoriesStore.fetchCategories()
    }
  } catch (e) {
    toast.error(e.message || 'Failed to load ticket.')
  } finally {
    loading.value = false
  }
}

function cancelEdit() {
  editMode.value = false
  editForm.value = {
    title: ticket.value?.title ?? '',
    description: ticket.value?.description ?? '',
    priority: ticket.value?.priority ?? 'Medium',
  }
}

async function onSaveEdit() {
  editSaving.value = true
  try {
    await ticketsStore.updateTicket(Number(props.id), {
      title: editForm.value.title,
      description: editForm.value.description,
      priority: editForm.value.priority,
    })
    toast.success('Ticket updated.')
    editMode.value = false
  } catch (e) {
    toast.error(e.message || 'Failed to update ticket.')
  } finally {
    editSaving.value = false
  }
}

async function onConfirmDelete() {
  deleteSaving.value = true
  try {
    await ticketsStore.deleteTicket(Number(props.id))
    toast.success('Ticket deleted.')
    showDeleteConfirm.value = false
    router.push(backLink.value)
  } catch (e) {
    toast.error(e.message || 'Failed to delete ticket.')
  } finally {
    deleteSaving.value = false
  }
}

async function onStatusChange() {
  if (!statusUpdate.value || statusUpdate.value === ticket.value?.status) return
  statusSaving.value = true
  try {
    await ticketsStore.updateStatus(Number(props.id), statusUpdate.value)
    toast.success('Status updated.')
  } catch (e) {
    toast.error(e.message || 'Failed to update status.')
  } finally {
    statusSaving.value = false
  }
}

async function onAssign() {
  if (!assignToId.value) return
  assignSaving.value = true
  try {
    await ticketsStore.assign(Number(props.id), Number(assignToId.value))
    toast.success('Ticket assigned.')
  } catch (e) {
    toast.error(e.message || 'Failed to assign.')
  } finally {
    assignSaving.value = false
  }
}

async function onCategoryChange() {
  categorySaving.value = true
  try {
    await ticketsStore.updateCategory(Number(props.id), categoryId.value)
    toast.success('Category updated.')
  } catch (e) {
    toast.error(e.message || 'Failed to update category.')
  } finally {
    categorySaving.value = false
  }
}

function formatDate(d) {
  if (!d) return ''
  return format(new Date(d), 'MMM d, yyyy HH:mm')
}

onMounted(() => load())
watch(() => props.id, () => load())
</script>
