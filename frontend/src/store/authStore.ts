import { create } from 'zustand'
import api from '../api/client'
import type { User } from '../api/types'

interface AuthState {
  token: string | null
  user: User | null
  loading: boolean
  login: (email: string, password: string) => Promise<void>
  register: (data: RegisterData) => Promise<void>
  logout: () => void
  fetchMe: () => Promise<void>
}

interface RegisterData {
  email: string
  password: string
  full_name: string
  role: string
  organization: string
}

export const useAuthStore = create<AuthState>((set) => ({
  token: localStorage.getItem('token'),
  user: null,
  loading: false,

  login: async (email, password) => {
    const form = new URLSearchParams()
    form.append('username', email)
    form.append('password', password)
    const { data } = await api.post('/auth/login', form, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    })
    localStorage.setItem('token', data.access_token)
    set({ token: data.access_token })
  },

  register: async (payload) => {
    await api.post('/auth/register', payload)
  },

  logout: () => {
    localStorage.removeItem('token')
    set({ token: null, user: null })
  },

  fetchMe: async () => {
    try {
      const { data } = await api.get<User>('/auth/me')
      set({ user: data })
    } catch {
      set({ token: null, user: null })
      localStorage.removeItem('token')
    }
  },
}))
