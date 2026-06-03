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
    async fetchAll(filters = {}) {
      this.loading = true
      this.error = null
      try {
        const params = {}
        if (filters.discipline) params.discipline = filters.discipline
        if (filters.year_from) params.year_from = filters.year_from
        if (filters.year_to) params.year_to = filters.year_to
        if (filters.importance_min) params.importance_min = filters.importance_min
        Object.keys(params).forEach(k => {
          if (params[k] === '' || params[k] === null || params[k] === undefined) {
            delete params[k]
          }
        })
        const [disciplines, years, keywords] = await Promise.all([
          getDisciplineStats(params),
          getYearTrends(params),
          getKeywordStats(params),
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
