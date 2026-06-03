import { defineStore } from 'pinia'
import { getDisciplineStats, getYearTrends, getKeywordStats } from '@/api/stats'

export const useStatsStore = defineStore('stats', {
  state: () => ({
    disciplineData: [],
    yearTrendData: [],
    keywordData: [],
    loading: false,
    error: null,
  }),
  actions: {
    async fetchAll() {
      this.loading = true
      this.error = null
      try {
        const [disciplines, years, keywords] = await Promise.all([
          getDisciplineStats(),
          getYearTrends(),
          getKeywordStats(),
        ])
        this.disciplineData = disciplines
        this.yearTrendData = years
        this.keywordData = keywords
      } catch (e) {
        this.error = e.message
      } finally {
        this.loading = false
      }
    },
  },
})
