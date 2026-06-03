import { defineStore } from 'pinia'
import { login as loginApi, register as registerApi } from '@/api/auth'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('token') || '',
    user: JSON.parse(localStorage.getItem('user') || 'null'),
    loading: false,
  }),
  getters: {
    isAuthenticated: (state) => !!state.token,
  },
  actions: {
    async login(email, password) {
      this.loading = true
      try {
        const res = await loginApi(email, password)
        this.token = res.token || res.access_token
        this.user = res.user || null
        localStorage.setItem('token', this.token)
        if (this.user) {
          localStorage.setItem('user', JSON.stringify(this.user))
        }
        return res
      } finally {
        this.loading = false
      }
    },
    async register(username, email, password) {
      this.loading = true
      try {
        const res = await registerApi(username, email, password)
        this.token = res.token || res.access_token
        this.user = res.user || null
        localStorage.setItem('token', this.token)
        if (this.user) {
          localStorage.setItem('user', JSON.stringify(this.user))
        }
        return res
      } finally {
        this.loading = false
      }
    },
    logout() {
      this.token = ''
      this.user = null
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    },
  },
})
