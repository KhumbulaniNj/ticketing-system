<template>
  <div class="min-h-screen bg-gray-50 flex">
    <!-- Mobile sidebar backdrop -->
    <button
      v-if="ui.sidebarOpen"
      type="button"
      class="md:hidden fixed inset-0 z-40 bg-black/50"
      aria-label="Close menu"
      @click="ui.setSidebarOpen(false)"
    />
    <Sidebar class="hidden md:flex" />
    <Sidebar
      v-if="ui.sidebarOpen"
      class="md:hidden fixed inset-y-0 left-0 z-50 flex w-56 flex-col shadow-xl"
    />
    <div class="flex-1 flex flex-col min-w-0">
      <Navbar />
      <main class="flex-1 p-4 md:p-6">
        <router-view v-slot="{ Component }">
          <component :is="Component" v-if="Component" />
          <div v-else class="text-gray-500">Loading…</div>
        </router-view>
      </main>
    </div>
  </div>
</template>

<script setup>
import Navbar from '../components/Navbar.vue'
import Sidebar from '../components/Sidebar.vue'
import { useUIStore } from '../stores/ui'

const ui = useUIStore()
</script>
