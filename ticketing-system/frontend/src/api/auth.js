import client from './client'

export function fetchCsrf() {
  return client.get('/csrf/')
}

export function login(credentials) {
  return client.post('/auth/login/', credentials)
}

export function logout() {
  return client.post('/auth/logout/')
}

export function register(data) {
  return client.post('/auth/register/', data)
}

export function getCurrentUser() {
  return client.get('/auth/user/')
}
