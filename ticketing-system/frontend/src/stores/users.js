import { defineStore } from 'pinia'
import { ref } from 'vue'
import { listUsers, createSupport, toggleUserActive } from '../api/users'

export const useUsersStore = defineStore('users', () => {
  const users = ref([])
  const loading = ref(false)

  async function fetchUsers(params = {}) {
    loading.value = true
    try {
      const { data } = await listUsers(params)
      users.value = data.results ?? data
      return data
    } finally {
      loading.value = false
    }
  }

  async function createSupportAgent(payload) {
    const { data } = await createSupport(payload)
    return data
  }

  async function toggleActive(id) {
    const { data } = await toggleUserActive(id)
    return data
  }

  return {
    users,
    loading,
    fetchUsers,
    createSupportAgent,
    toggleActive,
  }
})
