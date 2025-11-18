import axios from 'axios'
import { useAuthStore } from '../store/authStore'

const api = axios.create({
  baseURL: '/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = useAuthStore.getState().token
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      useAuthStore.getState().logout()
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// Auth
export const login = (email: string, password: string) =>
  api.post('/auth/login', new URLSearchParams({ username: email, password }), {
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
  })

export const register = (email: string, password: string, fullName?: string) =>
  api.post('/auth/register', { email, password, full_name: fullName })

// Projects
export const getProjects = (page = 1, pageSize = 20) =>
  api.get('/projects', { params: { page, page_size: pageSize } })

export const getProject = (id: string) =>
  api.get(`/projects/${id}`)

export const createProject = (name: string, description?: string) =>
  api.post('/projects', { name, description })

export const updateProject = (id: string, data: any) =>
  api.put(`/projects/${id}`, data)

export const deleteProject = (id: string) =>
  api.delete(`/projects/${id}`)

// Footage
export const uploadFootage = (projectId: string, file: File) => {
  const formData = new FormData()
  formData.append('file', file)
  return api.post(`/footage/${projectId}/upload`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export const getFootage = (projectId: string) =>
  api.get(`/footage/${projectId}/footage`)

export const getAnalysisStatus = (projectId: string, footageId: string) =>
  api.get(`/footage/${projectId}/footage/${footageId}/status`)

export const getSegments = (projectId: string, footageId: string) =>
  api.get(`/footage/${projectId}/footage/${footageId}/segments`)

export const getTranscript = (projectId: string, footageId: string) =>
  api.get(`/footage/${projectId}/footage/${footageId}/transcript`)

// Timeline
export const getTimelines = (projectId: string) =>
  api.get(`/timeline/${projectId}/timeline`)

export const getTimeline = (projectId: string, timelineId: string) =>
  api.get(`/timeline/${projectId}/timeline/${timelineId}`)

export const generateRoughCut = (projectId: string, params: any) =>
  api.post(`/timeline/${projectId}/rough-cut`, params)

export const updateTimeline = (projectId: string, timelineId: string, data: any) =>
  api.put(`/timeline/${projectId}/timeline/${timelineId}`, data)

// Suggestions
export const getSuggestions = (projectId: string) =>
  api.get(`/timeline/${projectId}/suggestions`)

export const updateSuggestion = (projectId: string, suggestionId: string, feedback: any) =>
  api.put(`/timeline/${projectId}/suggestions/${suggestionId}`, feedback)

// Assets
export const getAssetSuggestions = (projectId: string) =>
  api.get(`/assets/${projectId}/suggestions`)

export const searchAssets = (query: string, assetType: string, page = 1) =>
  api.post('/assets/search', { query, asset_type: assetType, page })

export const generateAssetSuggestions = (projectId: string) =>
  api.post(`/assets/${projectId}/generate-suggestions`)

// Export
export const createExport = (data: any) =>
  api.post('/export', data)

export const getExportStatus = (exportId: string) =>
  api.get(`/export/${exportId}`)

export const getExportPresets = () =>
  api.get('/export/presets/list')

export default api
