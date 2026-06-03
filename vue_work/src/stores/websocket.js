import { defineStore } from 'pinia'

export const useWebSocketStore = defineStore('websocket', {
  state: () => ({
    connected: false,
    newPapers: [],
    unreadCount: 0,
  }),
  actions: {
    addPaper(paper) {
      this.newPapers.unshift(paper)
      this.unreadCount++
    },
    markAsRead() {
      this.unreadCount = 0
    },
    setConnected(val) {
      this.connected = val
    },
  },
})
