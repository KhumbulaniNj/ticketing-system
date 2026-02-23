import client from './client'

export function listCategories() {
  return client.get('/categories/')
}

export function createCategory(data) {
  return client.post('/categories/', data)
}

export function updateCategory(id, data) {
  return client.patch(`/categories/${id}/`, data)
}

export function deleteCategory(id) {
  return client.delete(`/categories/${id}/`)
}
