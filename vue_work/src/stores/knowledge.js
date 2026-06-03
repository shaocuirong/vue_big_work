import { defineStore } from 'pinia'
import { getKnowledgeGraph, getDisciplines } from '@/api/knowledge'

export const useKnowledgeStore = defineStore('knowledge', {
  state: () => ({
    selectedDiscipline: 'Computer Science',
    disciplines: [],
    graphData: { nodes: [], links: [] },
    loading: false,
    error: null,
  }),
  actions: {
    async fetchDisciplines() {
      this.disciplines = await getDisciplines()
    },
    async fetchGraph(discipline) {
      this.loading = true
      this.error = null
      this.selectedDiscipline = discipline
      try {
        this.graphData = await getKnowledgeGraph(discipline)
      } catch (e) {
        this.error = e.message
      } finally {
        this.loading = false
      }
    },
  },
})
