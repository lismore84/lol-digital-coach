import axios from 'axios'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
})

export function getChampions() {
  return api.get('/champions')
}

export function getChampionsByRole(role) {
  return api.get(`/champions/role/${role}`)
}

export function getChampionStats(championId) {
  return api.get(`/champions/${championId}/stats`)
}

export function getAllStats() {
  return api.get('/stats')
}

export function predictSlot(context) {
  return api.post('/predict/slot', context)
}

export function predictComposition(context, topK = 10) {
  return api.post('/predict/composition', context, { params: { top_k: topK } })
}

export function predictFullBP(params) {
  return api.post('/predict/full-bp', null, { params })
}

export default api
