<template>
  <nav v-if="totalPages > 1" class="flex items-center justify-between border-t border-gray-200 px-4 py-3">
    <div class="flex flex-1 justify-between sm:hidden">
      <button
        type="button"
        class="relative inline-flex items-center rounded-md border border-gray-300 bg-white px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50"
        :disabled="currentPage <= 1"
        @click="$emit('update:page', currentPage - 1)"
      >
        Previous
      </button>
      <button
        type="button"
        class="relative ml-3 inline-flex items-center rounded-md border border-gray-300 bg-white px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50"
        :disabled="currentPage >= totalPages"
        @click="$emit('update:page', currentPage + 1)"
      >
        Next
      </button>
    </div>
    <div class="hidden sm:flex sm:flex-1 sm:items-center sm:justify-between">
      <p class="text-sm text-gray-700">
        Page <span class="font-medium">{{ currentPage }}</span> of <span class="font-medium">{{ totalPages }}</span>
      </p>
      <div class="flex gap-1">
        <button
          type="button"
          class="relative inline-flex items-center rounded border border-gray-300 bg-white px-3 py-1 text-sm text-gray-700 hover:bg-gray-50 disabled:opacity-50"
          :disabled="currentPage <= 1"
          @click="$emit('update:page', currentPage - 1)"
        >
          Previous
        </button>
        <button
          type="button"
          class="relative inline-flex items-center rounded border border-gray-300 bg-white px-3 py-1 text-sm text-gray-700 hover:bg-gray-50 disabled:opacity-50"
          :disabled="currentPage >= totalPages"
          @click="$emit('update:page', currentPage + 1)"
        >
          Next
        </button>
      </div>
    </div>
  </nav>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  currentPage: { type: Number, required: true },
  totalPages: { type: Number, required: true },
})

defineEmits(['update:page'])
</script>
