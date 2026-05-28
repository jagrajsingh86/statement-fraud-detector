import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export const api = axios.create({
  baseURL: API_BASE,
  timeout: 120000,
})

export async function analyzeFile(file, meta) {
  const fd = new FormData()
  fd.append('file', file)
  if (meta.student_name) fd.append('student_name', meta.student_name)
  if (meta.student_id) fd.append('student_id', meta.student_id)
  if (meta.claimed_bank) fd.append('claimed_bank', meta.claimed_bank)
  if (meta.claimed_country) fd.append('claimed_country', meta.claimed_country)
  const res = await api.post('/api/analyze', fd, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return res.data
}

export const fetchHistory = () => api.get('/api/history').then(r => r.data)
export const fetchAnalysis = (id) => api.get(`/api/analysis/${id}`).then(r => r.data)
export const fetchDuplicates = (id) => api.get(`/api/duplicates/${id}`).then(r => r.data)
export const deleteAnalysis = (id) => api.delete(`/api/analysis/${id}`).then(r => r.data)
export const fetchHealth = () => api.get('/api/health').then(r => r.data)
