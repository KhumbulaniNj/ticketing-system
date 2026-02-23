import client from './client'

export function listTickets(params) {
  return client.get('/tickets/', { params })
}

export function getTicket(id) {
  return client.get(`/tickets/${id}/`)
}

export function createTicket(data) {
  return client.post('/tickets/', data)
}

export function updateTicket(id, data) {
  return client.patch(`/tickets/${id}/`, data)
}

export function deleteTicket(id) {
  return client.delete(`/tickets/${id}/`)
}

export function updateTicketStatus(id, status) {
  return client.patch(`/tickets/${id}/status/`, { status })
}

export function assignTicket(id, assignedToId) {
  return client.patch(`/tickets/${id}/assign/`, { assigned_to_id: assignedToId })
}

export function updateTicketCategory(id, categoryId) {
  return client.patch(`/tickets/${id}/category/`, { category_id: categoryId })
}

export function getTicketStats() {
  return client.get('/tickets/stats/')
}

export function getTicketHistory(id) {
  return client.get(`/tickets/${id}/history/`)
}

export function getDashboardUser() {
  return client.get('/dashboard/user/')
}

export function getDashboardSupport() {
  return client.get('/dashboard/support/')
}

export function getDashboardAdmin() {
  return client.get('/dashboard/admin/')
}
