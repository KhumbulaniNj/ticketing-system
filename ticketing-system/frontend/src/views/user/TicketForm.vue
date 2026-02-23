<template>
  <div>
    <h1 class="text-2xl font-bold text-gray-900 mb-6">Create ticket</h1>
    <form @submit.prevent="onSubmit" class="max-w-2xl bg-white rounded-lg shadow border border-gray-200 p-6 space-y-4">
      <div>
        <label for="title" class="block text-sm font-medium text-gray-700 mb-1">Title</label>
        <input
          id="title"
          v-model="form.title"
          type="text"
          required
          maxlength="200"
          class="w-full rounded-lg border border-gray-300 bg-white text-gray-900 px-3 py-2 focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
          placeholder="Brief title"
        />
      </div>
      <div>
        <label for="description" class="block text-sm font-medium text-gray-700 mb-1">Description</label>
        <textarea
          id="description"
          v-model="form.description"
          rows="4"
          required
          class="w-full rounded-lg border border-gray-300 bg-white text-gray-900 px-3 py-2 focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
          placeholder="Describe your issue or request"
        />
      </div>
      <div>
        <label for="priority" class="block text-sm font-medium text-gray-700 mb-1">Priority</label>
        <select
          id="priority"
          v-model="form.priority"
          class="w-full rounded-lg border border-gray-300 bg-white text-gray-900 px-3 py-2 focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
        >
          <option value="Low">Low</option>
          <option value="Medium">Medium</option>
          <option value="High">High</option>
        </select>
      </div>
      <p v-if="error" class="text-sm text-red-600">{{ error }}</p>
      <div class="flex gap-2">
        <button
          type="submit"
          class="px-4 py-2 rounded-lg bg-primary-600 text-white font-medium hover:bg-primary-700 disabled:opacity-50"
          :disabled="loading"
        >
          {{ loading ? 'Creating...' : 'Create ticket' }}
        </button>
        <router-link to="/dashboard/tickets" class="px-4 py-2 rounded-lg border border-gray-300 text-gray-700 hover:bg-gray-50">
          Cancel
        </router-link>
      </div>
    </form>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useToast } from 'vue-toastification'
import { useTicketsStore } from '../../stores/tickets'
import { useCategoriesStore } from '../../stores/categories'

const router = useRouter()
const toast = useToast()
const ticketsStore = useTicketsStore()
const categoriesStore = useCategoriesStore()

const form = reactive({
  title: '',
  description: '',
  priority: 'Medium',
  category: null,
})
const loading = ref(false)
const error = ref('')

onMounted(() => {
  // Categories are admin-only for listing; user form doesn't need category for create (backend allows nullable)
})

async function onSubmit() {
  error.value = ''
  loading.value = true
  try {
    const payload = { title: form.title, description: form.description, priority: form.priority }
    if (form.category) payload.category = form.category
    await ticketsStore.createTicket(payload)
    toast.success('Ticket created.')
    router.push('/dashboard/tickets')
  } catch (e) {
    error.value = e.response?.data?.detail || e.message || 'Failed to create ticket.'
    toast.error(error.value)
  } finally {
    loading.value = false
  }
}
</script>
