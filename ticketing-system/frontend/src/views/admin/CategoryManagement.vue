<template>
  <div>
    <h1 class="text-2xl font-bold text-gray-900 mb-6">Category management</h1>

    <div class="bg-white rounded-lg shadow border border-gray-200 p-6 mb-8">
      <h2 class="text-lg font-semibold text-gray-900 mb-4">Add category</h2>
      <form @submit.prevent="onCreate" class="space-y-4 max-w-md">
        <div>
          <label for="cat_name" class="block text-sm font-medium text-gray-700 mb-1">Name</label>
          <input
            id="cat_name"
            v-model="form.name"
            type="text"
            required
            class="w-full rounded-lg border border-gray-300 px-3 py-2"
          />
        </div>
        <div>
          <label for="cat_desc" class="block text-sm font-medium text-gray-700 mb-1">Description (optional)</label>
          <textarea
            id="cat_desc"
            v-model="form.description"
            rows="2"
            class="w-full rounded-lg border border-gray-300 px-3 py-2"
          />
        </div>
        <p v-if="formError" class="text-sm text-red-600">{{ formError }}</p>
        <button
          type="submit"
          class="px-4 py-2 rounded-lg bg-primary-600 text-white font-medium hover:bg-primary-700 disabled:opacity-50"
          :disabled="formLoading"
        >
          {{ formLoading ? 'Adding...' : 'Add category' }}
        </button>
      </form>
    </div>

    <div v-if="categoriesStore.loading" class="flex justify-center py-12">
      <LoadingSpinner />
    </div>
    <div v-else class="bg-white rounded-lg shadow border border-gray-200 overflow-hidden">
      <table class="min-w-full divide-y divide-gray-200">
        <thead class="bg-gray-50">
          <tr>
            <th class="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Name</th>
            <th class="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Description</th>
            <th class="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Actions</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-gray-200">
          <tr v-for="c in categoriesStore.categories" :key="c.id" class="hover:bg-gray-50">
            <td class="px-4 py-2 text-sm text-gray-900">{{ c.name }}</td>
            <td class="px-4 py-2 text-sm text-gray-600">{{ c.description || '—' }}</td>
            <td class="px-4 py-2 text-sm flex gap-2">
              <button
                v-if="editingId !== c.id"
                type="button"
                class="text-primary-600 hover:text-primary-700"
                @click="startEdit(c)"
              >
                Edit
              </button>
              <template v-else>
                <input
                  v-model="editName"
                  type="text"
                  class="rounded border border-gray-300 px-2 py-1 text-sm w-32"
                />
                <button type="button" class="text-green-600 hover:text-green-700" @click="saveEdit">Save</button>
                <button type="button" class="text-gray-600" @click="cancelEdit">Cancel</button>
              </template>
              <button
                type="button"
                class="text-red-600 hover:text-red-700"
                @click="confirmDelete(c)"
              >
                Delete
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <ConfirmationModal
      v-model="deleteModal"
      title="Delete category"
      :message="deleteConfirmMessage"
      confirm-text="Delete"
      confirm-variant="danger"
      @confirm="doDelete"
    />
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useToast } from 'vue-toastification'
import { useCategoriesStore } from '../../stores/categories'
import LoadingSpinner from '../../components/LoadingSpinner.vue'
import ConfirmationModal from '../../components/ConfirmationModal.vue'

const toast = useToast()
const categoriesStore = useCategoriesStore()

const categoryToDelete = ref(null)
const deleteConfirmMessage = computed(() => {
  const name = categoryToDelete.value?.name ?? 'this category'
  return `Delete category "${name}"?`
})

const form = reactive({ name: '', description: '' })
const formLoading = ref(false)
const formError = ref('')
const editingId = ref(null)
const editName = ref('')
const deleteModal = ref(false)

async function fetch() {
  await categoriesStore.fetchCategories()
}

async function onCreate() {
  formError.value = ''
  formLoading.value = true
  try {
    await categoriesStore.create({ name: form.name, description: form.description })
    toast.success('Category added.')
    form.name = ''
    form.description = ''
    await fetch()
  } catch (e) {
    formError.value = e.response?.data?.detail || e.message || 'Failed to add.'
    toast.error(formError.value)
  } finally {
    formLoading.value = false
  }
}

function startEdit(c) {
  editingId.value = c.id
  editName.value = c.name
}

function cancelEdit() {
  editingId.value = null
}

async function saveEdit() {
  if (!editingId.value) return
  try {
    await categoriesStore.update(editingId.value, { name: editName.value })
    toast.success('Category updated.')
    editingId.value = null
    await fetch()
  } catch (e) {
    toast.error(e.message || 'Failed to update.')
  }
}

function confirmDelete(c) {
  categoryToDelete.value = c
  deleteModal.value = true
}

async function doDelete() {
  if (!categoryToDelete.value) return
  try {
    await categoriesStore.remove(categoryToDelete.value.id)
    toast.success('Category deleted.')
    categoryToDelete.value = null
    deleteModal.value = false
    await fetch()
  } catch (e) {
    toast.error(e.message || 'Failed to delete.')
  }
}

onMounted(() => fetch())
</script>
