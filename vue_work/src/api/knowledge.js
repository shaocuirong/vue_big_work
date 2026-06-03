import request from './request'

export function getKnowledgeGraph(discipline) {
  return request.get(`/knowledge/${discipline}`)
}

export function getDisciplines() {
  return request.get('/knowledge/disciplines')
}
