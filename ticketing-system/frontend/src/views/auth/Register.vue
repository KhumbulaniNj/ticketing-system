<template>
  <div class="min-h-screen flex items-center justify-center bg-gradient-to-br from-slate-900 via-primary-900 to-slate-800 px-4">
    <div class="w-full max-w-md bg-white rounded-xl shadow-xl p-8">
      <h1 class="text-2xl font-bold text-gray-900 mb-6">Create account</h1>
      <form @submit.prevent="onSubmit" class="space-y-4">
        <div>
          <label for="username" class="block text-sm font-medium text-gray-700 mb-1">Username</label>
          <input
            id="username"
            v-model="form.username"
            type="text"
            required
            class="w-full rounded-lg border border-gray-300 px-3 py-2 focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
            placeholder="Username"
          />
        </div>
        <div>
          <label for="email" class="block text-sm font-medium text-gray-700 mb-1">Email</label>
          <input
            id="email"
            v-model="form.email"
            type="email"
            required
            class="w-full rounded-lg border border-gray-300 px-3 py-2 focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
            placeholder="Email"
          />
        </div>
        <div>
          <label for="password" class="block text-sm font-medium text-gray-700 mb-1">Password</label>
          <input
            id="password"
            v-model="form.password"
            type="password"
            required
            minlength="8"
            class="w-full rounded-lg border border-gray-300 px-3 py-2 focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
            placeholder="Password"
          />
        </div>
        <div>
          <label for="password_confirm" class="block text-sm font-medium text-gray-700 mb-1">Confirm password</label>
          <input
            id="password_confirm"
            v-model="form.password_confirm"
            type="password"
            required
            class="w-full rounded-lg border border-gray-300 px-3 py-2 focus:border-primary-500 focus:ring-1 focus:ring-primary-500"
            placeholder="Confirm password"
          />
          <p v-if="form.password && form.password_confirm && form.password !== form.password_confirm" class="text-sm text-red-600 mt-1">Passwords do not match</p>
        </div>
        <p v-if="error" class="text-sm text-red-600">{{ error }}</p>
        <button
          type="submit"
          class="w-full py-2.5 px-4 rounded-lg bg-primary-600 text-white font-medium hover:bg-primary-700 disabled:opacity-50"
          :disabled="loading || (form.password !== form.password_confirm)"
        >
          {{ loading ? 'Creating...' : 'Register' }}
        </button>
      </form>
      <p class="mt-4 text-center text-sm text-gray-600">
        Already have an account?
        <router-link to="/login" class="text-primary-600 hover:text-primary-700">Sign in</router-link>
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useToast } from 'vue-toastification'
import { useAuthStore } from '../../stores/auth'

const router = useRouter()
const toast = useToast()
const auth = useAuthStore()

const form = reactive({
  username: '',
  email: '',
  password: '',
  password_confirm: '',
})
const loading = ref(false)
const error = ref('')

async function onSubmit() {
  error.value = ''
  if (form.password !== form.password_confirm) {
    error.value = 'Passwords do not match'
    return
  }
  loading.value = true
  try {
    await auth.register(form)
    toast.success('Account created!')
    router.push('/dashboard')
  } catch (e) {
    const d = e.response?.data
    if (d && typeof d === 'object') {
      const first = Object.keys(d)[0]
      error.value = Array.isArray(d[first]) ? d[first][0] : d[first]
    } else {
      error.value = e.message || 'Registration failed.'
    }
    toast.error(error.value)
  } finally {
    loading.value = false
  }
}
</script>
