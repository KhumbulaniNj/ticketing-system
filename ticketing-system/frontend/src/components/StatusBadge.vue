<template>
  <span
    class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium"
    :class="statusClass"
  >
    {{ status }}
  </span>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  status: { type: String, required: true },
})

const statusClass = computed(() => {
  const map = {
    Open: 'bg-blue-100 text-blue-800',
    'In Progress': 'bg-amber-100 text-amber-800',
    Resolved: 'bg-green-100 text-green-800',
  }
  return map[props.status] || 'bg-gray-100 text-gray-800'
})
</script>
