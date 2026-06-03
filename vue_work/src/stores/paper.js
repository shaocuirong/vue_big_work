import { defineStore } from 'pinia'
import { getPapers, getPaper, createPaper, updatePaper, deletePaper } from '@/api/paper'

export const usePaperStore = defineStore('paper', {
  state: () => ({
    papers: [],
    currentPaper: null,
    total: 0,
    page: 1,
    pageSize: 12,
    filters: {
      search: '',
      discipline: '',
      tag: '',
      sortBy: 'created_at',
      sortOrder: 'desc',
      year_from: null,
      year_to: null,
      importance_min: null,
    },
    selectedDisciplines: [],
    loading: false,
    error: null,
  }),
  actions: {
    async fetchPapers() {
      this.loading = true
      this.error = null
      try {
        const params = {
          page: this.page,
          page_size: this.pageSize,
          search: this.filters.search,
          sort_by: this.filters.sortBy,
          sort_order: this.filters.sortOrder,
          year_from: this.filters.year_from,
          year_to: this.filters.year_to,
          importance_min: this.filters.importance_min,
        }
        if (this.selectedDisciplines.length > 0) {
          params.discipline = this.selectedDisciplines.join(',')
        }
        Object.keys(params).forEach(k => {
          if (params[k] === '' || params[k] === null || params[k] === undefined) {
            delete params[k]
          }
        })
        const res = await getPapers(params)
        this.papers = res.items
        this.total = res.total
      } catch (e) {
        this.error = e.message
      } finally {
        this.loading = false
      }
    },
    async fetchPaper(id) {
      this.loading = true
      try {
        this.currentPaper = await getPaper(id)
      } finally {
        this.loading = false
      }
    },
    async create(data) {
      const paper = await createPaper(data)
      return paper
    },
    async update(id, data) {
      const paper = await updatePaper(id, data)
      this.currentPaper = paper
      return paper
    },
    async remove(id) {
      await deletePaper(id)
    },
    setFilters(filters) {
      Object.assign(this.filters, filters)
      this.page = 1
    },
    setPage(page) {
      this.page = page
    },
    setSelectedDisciplines(disciplines) {
      this.selectedDisciplines = disciplines
      this.page = 1
    },
  },
})
