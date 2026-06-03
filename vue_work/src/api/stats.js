import request from './request'

export function getDisciplineStats() {
  return request.get('/stats/disciplines')
}

export function getYearTrends() {
  return request.get('/stats/year-trends')
}

export function getKeywordStats() {
  return request.get('/stats/keywords')
}
