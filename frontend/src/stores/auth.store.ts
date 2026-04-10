import { create } from 'zustand'
import { login, register } from '@/services/auth.service'

interface AuthState {
  token: string | null
  isAuthenticated: boolean
  login: (email: string, password: string) => Promise<void>
  register: (email: string, username: string, password: string) => Promise<void>
  logout: () => void
}

export const useAuthStore = create<AuthState>((set) => ({
  token: localStorage.getItem('access_token'),
  isAuthenticated: !!localStorage.getItem('access_token'),

  login: async (email, password) => {
    const { access_token } = await login(email, password)
    localStorage.setItem('access_token', access_token)
    set({ token: access_token, isAuthenticated: true })
  },

  register: async (email, username, password) => {
    const { access_token } = await register(email, username, password)
    localStorage.setItem('access_token', access_token)
    set({ token: access_token, isAuthenticated: true })
  },

  logout: () => {
    localStorage.removeItem('access_token')
    set({ token: null, isAuthenticated: false })
  },
}))
