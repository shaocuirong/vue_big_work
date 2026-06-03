import { defineStore } from 'pinia'
import {
  getMyPapers, getBookmarks, addBookmark, removeBookmark, updateBookmark,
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
  getters: {
    masteryStats(state) {
      const papers = state.bookmarkedPapers || []
      const total = papers.length
      const mastered = papers.filter(p => p.mastery === 'mastered').length
      const applied = papers.filter(p => p.mastery === 'applied').length
      const inProgress = papers.filter(p => ['reading', 'understanding'].includes(p.mastery)).length
      const notStarted = papers.filter(p => !p.mastery || p.mastery === 'unread').length
      const rate = total > 0 ? Math.round(((mastered + applied) / total) * 100) : 0
      return {
        total,
        masteredApplied: mastered + applied,
        inProgress,
        notStarted,
        rate,
      }
    },
  },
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
    async setMastery(paperId, masteryLevel) {
      const bookmark = this.bookmarks.find(b => b.paper_id === paperId)
      if (!bookmark) return
      await updateBookmark(bookmark.id, { mastery: masteryLevel })
      const paper = this.bookmarkedPapers.find(p => p.id === paperId)
      if (paper) {
        paper.mastery = masteryLevel
      }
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
