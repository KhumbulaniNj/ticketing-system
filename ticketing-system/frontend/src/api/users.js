import client from './client'

export function listUsers(params) {
  return client.get('/users/', { params })
}

export function createSupport(data) {
  return client.post('/users/create-support/', data)
}

export function toggleUserActive(id) {
  return client.patch(`/users/${id}/toggle-active/`)
}
