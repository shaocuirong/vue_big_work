import { defineStore } from 'pinia'
import { getGraphRelations } from '@/api/graph'

export const useGraphStore = defineStore('graph', {
  state: () => ({
    nodes: [],
    links: [],
    nodeCount: 0,
    linkCount: 0,
    loading: false,
    error: null,
    filters: {
      discipline: [],
      year_from: null,
      year_to: null,
      importance_min: null,
      relation_types: [],
    },
  }),
  actions: {
    async fetchGraph(filters = {}) {
      this.loading = true
      this.error = null
      this.filters = { ...this.filters, ...filters }
      try {
        const params = {}
        if (this.filters.discipline && this.filters.discipline.length > 0) {
          params.discipline = this.filters.discipline.join(',')
        }
        if (this.filters.year_from) params.year_from = this.filters.year_from
        if (this.filters.year_to) params.year_to = this.filters.year_to
        if (this.filters.importance_min) params.importance_min = this.filters.importance_min
        if (this.filters.relation_types && this.filters.relation_types.length > 0) {
          params.relation_types = this.filters.relation_types.join(',')
        }
        const data = await getGraphRelations(params)
        this.nodes = data.nodes || []
        this.links = data.links || []
        this.nodeCount = this.nodes.length
        this.linkCount = this.links.length
      } catch (e) {
        this.error = e.message
      } finally {
        this.loading = false
      }
    },
  },
})
