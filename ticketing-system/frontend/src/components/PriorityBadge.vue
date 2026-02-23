<template>
  <span
    class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium"
    :class="priorityClass"
  >
    {{ priority }}
  </span>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  priority: { type: String, required: true },
})

const priorityClass = computed(() => {
  const map = {
    Low: 'bg-gray-100 text-gray-800',
    Medium: 'bg-blue-100 text-blue-800',
    High: 'bg-red-100 text-red-800',
  }
  return map[props.priority] || 'bg-gray-100 text-gray-800'
})
</script>
