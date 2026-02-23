import { defineStore } from 'pinia'
import { ref } from 'vue'
import { listCategories, createCategory, updateCategory, deleteCategory } from '../api/categories'

export const useCategoriesStore = defineStore('categories', () => {
  const categories = ref([])
  const loading = ref(false)

  async function fetchCategories() {
    loading.value = true
    try {
      const { data } = await listCategories()
      categories.value = data.results ?? (Array.isArray(data) ? data : [])
      return categories.value
    } finally {
      loading.value = false
    }
  }

  async function create(payload) {
    const { data } = await createCategory(payload)
    return data
  }

  async function update(id, payload) {
    const { data } = await updateCategory(id, payload)
    return data
  }

  async function remove(id) {
    await deleteCategory(id)
  }

  return {
    categories,
    loading,
    fetchCategories,
    create,
    update,
    remove,
  }
})
