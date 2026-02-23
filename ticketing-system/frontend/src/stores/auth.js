import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { fetchCsrf, login as apiLogin, logout as apiLogout, register as apiRegister, getCurrentUser } from '../api/auth'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const loading = ref(false)
  const initialized = ref(false)

  const isAuthenticated = computed(() => !!user.value)
  const isAdmin = computed(() => user.value?.role === 'Admin')
  const isSupport = computed(() => user.value?.role === 'Support')
  const isUser = computed(() => user.value?.role === 'User')

  async function ensureCsrf() {
    await fetchCsrf()
  }

  async function init() {
    if (initialized.value) return
    loading.value = true
    try {
      await ensureCsrf()
      const { data } = await getCurrentUser()
      user.value = data
    } catch {
      user.value = null
    } finally {
      loading.value = false
      initialized.value = true
    }
  }

  async function login(credentials) {
    await ensureCsrf()
    const { data } = await apiLogin(credentials)
    user.value = data
    return data
  }

  async function logout() {
    try {
      await apiLogout()
    } finally {
      user.value = null
      initialized.value = false
    }
  }

  async function register(formData) {
    await ensureCsrf()
    const { data } = await apiRegister(formData)
    user.value = data
    return data
  }

  function setUser(data) {
    user.value = data
  }

  return {
    user,
    loading,
    initialized,
    isAuthenticated,
    isAdmin,
    isSupport,
    isUser,
    ensureCsrf,
    init,
    login,
    logout,
    register,
    setUser,
  }
})
