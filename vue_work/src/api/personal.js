import request from './request'

export function getMyPapers() {
  return request.get('/personal/papers')
}

export function getBookmarks() {
  return request.get('/personal/bookmarks')
}

export function addBookmark(paperId) {
  return request.post('/personal/bookmarks', { paper_id: paperId })
}

export function removeBookmark(id) {
  return request.delete(`/personal/bookmarks/${id}`)
}

export function getBookmarkedPapers() {
  return request.get('/personal/bookmarks/papers')
}

export function getNotes() {
  return request.get('/personal/notes')
}

export function createNote(paperId, content) {
  return request.post('/personal/notes', { paper_id: paperId, content })
}

export function updateNote(id, content) {
  return request.put(`/personal/notes/${id}`, { content })
}

export function updateBookmark(id, data) {
  return request.put(`/personal/bookmarks/${id}`, data)
}

export function deleteNote(id) {
  return request.delete(`/personal/notes/${id}`)
}
