import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useUIStore = defineStore('ui', () => {
  const sidebarOpen = ref(false)

  function setSidebarOpen(value) {
    sidebarOpen.value = !!value
  }

  function toggleSidebar() {
    sidebarOpen.value = !sidebarOpen.value
  }

  return {
    sidebarOpen,
    setSidebarOpen,
    toggleSidebar,
  }
})
