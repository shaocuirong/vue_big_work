import request from './request'

export function getGraphRelations(params) {
  return request.get('/graph/relations', { params })
}
