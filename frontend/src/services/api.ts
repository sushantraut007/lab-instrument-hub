import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export const api = axios.create({
  baseURL: `${API_URL}/api`,
  headers: { 'Content-Type': 'application/json' },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export const instrumentsApi = {
  list: (params?: Record<string, string>) => api.get('/instruments', { params }),
  get: (id: string) => api.get(`/instruments/${id}`),
  create: (data: unknown) => api.post('/instruments', data),
  update: (id: string, data: unknown) => api.put(`/instruments/${id}`, data),
  delete: (id: string) => api.delete(`/instruments/${id}`),
  start: (id: string) => api.post(`/instruments/${id}/start`),
  stop: (id: string) => api.post(`/instruments/${id}/stop`),
}

export const readingsApi = {
  list: (params?: Record<string, string | number>) => api.get('/readings', { params }),
  getHistory: (instrumentId: string, hours?: number) => 
    api.get(`/readings/instruments/${instrumentId}/history`, { params: { hours } }),
}

export const alertsApi = {
  list: (params?: Record<string, string>) => api.get('/alerts', { params }),
  getActive: () => api.get('/alerts/active'),
  acknowledge: (id: string) => api.post(`/alerts/${id}/acknowledge`, {}),
  resolve: (id: string, notes?: string) => api.post(`/alerts/${id}/resolve`, { resolution_notes: notes }),
}

export function createWebSocket(): WebSocket {
  const wsUrl = API_URL.replace('http', 'ws')
  return new WebSocket(`${wsUrl}/api/ws/live`)
}
