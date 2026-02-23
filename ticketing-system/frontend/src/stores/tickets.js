import { defineStore } from 'pinia'
import { ref } from 'vue'
import * as api from '../api/tickets'

export const useTicketsStore = defineStore('tickets', () => {
  const list = ref({ results: [], count: 0 })
  const currentTicket = ref(null)
  const stats = ref(null)
  const history = ref([])
  const loading = ref(false)

  async function fetchTickets(params = {}) {
    loading.value = true
    try {
      const { data } = await api.listTickets(params)
      list.value = {
        results: data.results ?? data ?? [],
        count: data.count ?? (Array.isArray(data) ? data.length : 0),
      }
      return list.value
    } catch (e) {
      list.value = { results: [], count: 0 }
      throw e
    } finally {
      loading.value = false
    }
  }

  async function fetchTicket(id) {
    loading.value = true
    try {
      const { data } = await api.getTicket(id)
      currentTicket.value = data
      return data
    } finally {
      loading.value = false
    }
  }

  async function createTicket(payload) {
    const { data } = await api.createTicket(payload)
    return data
  }

  async function updateTicket(id, payload) {
    const { data } = await api.updateTicket(id, payload)
    if (currentTicket.value?.id === id) currentTicket.value = data
    return data
  }

  async function deleteTicket(id) {
    await api.deleteTicket(id)
    if (currentTicket.value?.id === id) clearCurrent()
  }

  async function updateStatus(id, status) {
    const { data } = await api.updateTicketStatus(id, status)
    if (currentTicket.value?.id === id) currentTicket.value = data
    return data
  }

  async function assign(id, assignedToId) {
    const { data } = await api.assignTicket(id, assignedToId)
    if (currentTicket.value?.id === id) currentTicket.value = data
    return data
  }

  async function updateCategory(id, categoryId) {
    const { data } = await api.updateTicketCategory(id, categoryId)
    if (currentTicket.value?.id === id) currentTicket.value = data
    return data
  }

  async function fetchStats() {
    const { data } = await api.getTicketStats()
    stats.value = data
    return data
  }

  async function fetchHistory(id) {
    const { data } = await api.getTicketHistory(id)
    history.value = data
    return data
  }

  function clearCurrent() {
    currentTicket.value = null
    history.value = []
  }

  return {
    list,
    currentTicket,
    stats,
    history,
    loading,
    fetchTickets,
    fetchTicket,
    createTicket,
    updateTicket,
    deleteTicket,
    updateStatus,
    assign,
    updateCategory,
    fetchStats,
    fetchHistory,
    clearCurrent,
  }
})
