import axios from 'axios'

const client = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
  },
})

// Get CSRF token from cookie (Django sets it in cookie name csrftoken)
function getCsrfToken() {
  const name = 'csrftoken'
  let cookieValue = null
  if (document.cookie && document.cookie !== '') {
    const cookies = document.cookie.split(';')
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim()
      if (cookie.substring(0, name.length + 1) === name + '=') {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1))
        break
      }
    }
  }
  return cookieValue
}

client.interceptors.request.use((config) => {
  const token = getCsrfToken()
  if (token && ['post', 'put', 'patch', 'delete'].includes(config.method?.toLowerCase())) {
    config.headers['X-CSRFToken'] = token
  }
  return config
})

client.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 403) {
      error.message = error.response?.data?.detail || "You don't have permission to perform this action."
    } else if (error.response?.status === 404) {
      error.message = error.response?.data?.detail || 'Resource not found.'
    } else if (error.response?.status === 400) {
      const data = error.response.data
      if (typeof data === 'object' && !data.detail) {
        const firstKey = Object.keys(data)[0]
        error.message = Array.isArray(data[firstKey]) ? data[firstKey][0] : data[firstKey]
      } else {
        error.message = data?.detail || 'Bad request.'
      }
    } else if (error.response?.status === 429) {
      error.message = error.response?.data?.detail || 'Too many attempts. Please try again later.'
    } else if (error.response?.status >= 500) {
      error.message = 'A server error occurred. Please try again later.'
    }
    return Promise.reject(error)
  }
)

export default client
