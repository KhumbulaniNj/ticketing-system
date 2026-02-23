<template>
  <div>
    <h1 class="text-2xl font-bold text-gray-900 mb-6">User management</h1>

    <div class="bg-white rounded-lg shadow border border-gray-200 p-6 mb-8">
      <h2 class="text-lg font-semibold text-gray-900 mb-4">Create support agent</h2>
      <form @submit.prevent="onCreateSupport" class="space-y-4 max-w-md">
        <div>
          <label for="sup_username" class="block text-sm font-medium text-gray-700 mb-1">Username</label>
          <input
            id="sup_username"
            v-model="supportForm.username"
            type="text"
            required
            class="w-full rounded-lg border border-gray-300 px-3 py-2"
          />
        </div>
        <div>
          <label for="sup_email" class="block text-sm font-medium text-gray-700 mb-1">Email</label>
          <input
            id="sup_email"
            v-model="supportForm.email"
            type="email"
            required
            class="w-full rounded-lg border border-gray-300 px-3 py-2"
          />
        </div>
        <div>
          <label for="sup_password" class="block text-sm font-medium text-gray-700 mb-1">Password</label>
          <input
            id="sup_password"
            v-model="supportForm.password"
            type="password"
            required
            minlength="8"
            class="w-full rounded-lg border border-gray-300 px-3 py-2"
          />
        </div>
        <p v-if="supportError" class="text-sm text-red-600">{{ supportError }}</p>
        <button
          type="submit"
          class="px-4 py-2 rounded-lg bg-primary-600 text-white font-medium hover:bg-primary-700 disabled:opacity-50"
          :disabled="supportLoading"
        >
          {{ supportLoading ? 'Creating...' : 'Create support agent' }}
        </button>
      </form>
    </div>

    <div class="mb-4 flex flex-wrap gap-2">
      <select v-model="roleFilter" class="rounded-lg border border-gray-300 px-3 py-2 text-sm" @change="fetch">
        <option value="">All roles</option>
        <option value="Admin">Admin</option>
        <option value="Support">Support</option>
        <option value="User">User</option>
      </select>
    </div>
    <div v-if="usersStore.loading" class="flex justify-center py-12">
      <LoadingSpinner />
    </div>
    <div v-else class="bg-white rounded-lg shadow border border-gray-200 overflow-hidden">
      <table class="min-w-full divide-y divide-gray-200">
        <thead class="bg-gray-50">
          <tr>
            <th class="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Username</th>
            <th class="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Email</th>
            <th class="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Role</th>
            <th class="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Active</th>
            <th class="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Actions</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-gray-200">
          <tr v-for="u in usersStore.users" :key="u.id" class="hover:bg-gray-50">
            <td class="px-4 py-2 text-sm text-gray-900">{{ u.username }}</td>
            <td class="px-4 py-2 text-sm text-gray-600">{{ u.email }}</td>
            <td class="px-4 py-2 text-sm"><span class="px-2 py-0.5 rounded bg-gray-100">{{ u.role }}</span></td>
            <td class="px-4 py-2 text-sm">{{ u.is_active ? 'Yes' : 'No' }}</td>
            <td class="px-4 py-2 text-sm">
              <button
                v-if="u.role !== 'Admin' && u.id !== auth.user?.id"
                type="button"
                class="text-primary-600 hover:text-primary-700"
                :disabled="toggleLoading === u.id"
                @click="toggleActive(u)"
              >
                {{ u.is_active ? 'Deactivate' : 'Activate' }}
              </button>
              <span v-else class="text-gray-400">—</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <ConfirmationModal
      v-model="confirmModal"
      title="Confirm"
      :message="confirmMessage"
      confirm-text="Yes"
      confirm-variant="danger"
      @confirm="doToggleActive"
    />
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useToast } from 'vue-toastification'
import { useAuthStore } from '../../stores/auth'
import { useUsersStore } from '../../stores/users'
import LoadingSpinner from '../../components/LoadingSpinner.vue'
import ConfirmationModal from '../../components/ConfirmationModal.vue'

const toast = useToast()
const auth = useAuthStore()
const usersStore = useUsersStore()

const roleFilter = ref('')
const supportForm = reactive({ username: '', email: '', password: '' })
const supportLoading = ref(false)
const supportError = ref('')
const toggleLoading = ref(null)
const confirmModal = ref(false)
const confirmMessage = ref('')
let userToToggle = null

async function fetch() {
  const params = {}
  if (roleFilter.value) params.role = roleFilter.value
  await usersStore.fetchUsers(params)
}

async function onCreateSupport() {
  supportError.value = ''
  supportLoading.value = true
  try {
    await usersStore.createSupportAgent(supportForm)
    toast.success('Support agent created.')
    supportForm.username = ''
    supportForm.email = ''
    supportForm.password = ''
    await fetch()
  } catch (e) {
    const d = e.response?.data
    supportError.value = (d && (Array.isArray(d.email) ? d.email[0] : d.email)) || d?.username?.[0] || e.message || 'Failed to create.'
    toast.error(supportError.value)
  } finally {
    supportLoading.value = false
  }
}

function toggleActive(u) {
  userToToggle = u
  confirmMessage.value = u.is_active
    ? `Deactivate user "${u.username}"?`
    : `Activate user "${u.username}"?`
  confirmModal.value = true
}

async function doToggleActive() {
  if (!userToToggle) return
  toggleLoading.value = userToToggle.id
  try {
    await usersStore.toggleActive(userToToggle.id)
    toast.success(userToToggle.is_active ? 'User deactivated.' : 'User activated.')
    await fetch()
  } catch (e) {
    toast.error(e.message || 'Failed to update.')
  } finally {
    toggleLoading.value = null
    userToToggle = null
  }
}

onMounted(() => fetch())
</script>
