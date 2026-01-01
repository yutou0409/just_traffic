import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/api'

export const useUserStore = defineStore('user', () => {
  const user = ref(null)
  const token = ref(localStorage.getItem('token') || '')

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => user.value?.role === 'admin')
  const isAnalyst = computed(() => user.value?.role === 'analyst')

  async function login(credentials) {
    try {
      const response = await api.auth.login(credentials)
      if (response.code === 200) {
        token.value = response.data.tokens.access
        user.value = response.data.user
        localStorage.setItem('token', token.value)
        localStorage.setItem('refreshToken', response.data.tokens.refresh)
        return { success: true }
      }
      return { success: false, message: response.message }
    } catch (error) {
      return { success: false, message: error.message }
    }
  }

  async function register(data) {
    try {
      const response = await api.auth.register(data)
      if (response.code === 200) {
        token.value = response.data.tokens.access
        user.value = response.data.user
        localStorage.setItem('token', token.value)
        localStorage.setItem('refreshToken', response.data.tokens.refresh)
        return { success: true }
      }
      return { success: false, message: response.message }
    } catch (error) {
      return { success: false, message: error.message }
    }
  }

  async function fetchProfile() {
    try {
      const response = await api.auth.getProfile()
      if (response.code === 200) {
        user.value = response.data
      }
    } catch (error) {
      console.error('Failed to fetch profile:', error)
    }
  }

  function logout() {
    user.value = null
    token.value = ''
    localStorage.removeItem('token')
    localStorage.removeItem('refreshToken')
  }

  return {
    user,
    token,
    isLoggedIn,
    isAdmin,
    isAnalyst,
    login,
    register,
    fetchProfile,
    logout
  }
})
