import request from './request'

export function getDisciplineStats(params) {
  return request.get('/stats/disciplines', { params })
}

export function getYearTrends(params) {
  return request.get('/stats/year-trends', { params })
}

export function getKeywordStats(params) {
  return request.get('/stats/keywords', { params })
}
