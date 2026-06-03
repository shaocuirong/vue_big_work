import { defineStore } from 'pinia'
import {
  getMyPapers, getBookmarks, addBookmark, removeBookmark,
  getBookmarkedPapers, getNotes, createNote, updateNote, deleteNote,
} from '@/api/personal'

export const usePersonalStore = defineStore('personal', {
  state: () => ({
    myPapers: [],
    bookmarks: [],
    bookmarkedPapers: [],
    notes: [],
    loading: false,
    error: null,
  }),
  actions: {
    async fetchAll() {
      this.loading = true
      try {
        const [papers, bookmarks, notes] = await Promise.all([
          getMyPapers(),
          getBookmarkedPapers(),
          getNotes(),
        ])
        this.myPapers = papers
        this.bookmarkedPapers = bookmarks
        this.notes = notes
      } catch (e) {
        this.error = e.message
      } finally {
        this.loading = false
      }
    },
    async fetchBookmarks() {
      this.bookmarks = await getBookmarks()
    },
    isBookmarked(paperId) {
      return this.bookmarkedPapers.some(p => p.id === paperId)
    },
    async toggleBookmark(paper) {
      const existing = this.bookmarks.find(b => b.paper_id === paper.id)
      if (existing) {
        await removeBookmark(existing.id)
        this.bookmarkedPapers = this.bookmarkedPapers.filter(p => p.id !== paper.id)
      } else {
        await addBookmark(paper.id)
        this.bookmarkedPapers.push(paper)
      }
      await this.fetchBookmarks()
    },
    async addNote(paperId, content) {
      await createNote(paperId, content)
      await this.fetchAll()
    },
    async editNote(id, content) {
      await updateNote(id, content)
      await this.fetchAll()
    },
    async removeNote(id) {
      await deleteNote(id)
      await this.fetchAll()
    },
  },
})
