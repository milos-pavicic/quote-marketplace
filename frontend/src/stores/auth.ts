import { defineStore } from 'pinia'
import { ref } from 'vue'

import { api } from '../api/client'
import { queryClient } from '../api/queries'
import type { RegisterRequest, UserRead } from '../api/types'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<UserRead | null>(null)
  const loaded = ref(false)

  /** Who is logged in, from the session cookie; a 401 means nobody. */
  async function fetchMe(): Promise<void> {
    const { data } = await api.GET('/api/auth/me')
    user.value = data ?? null
    loaded.value = true
  }

  async function login(email: string, password: string): Promise<void> {
    const { data, error } = await api.POST('/api/auth/login', { body: { email, password } })
    if (error) throw error
    user.value = data
  }

  async function register(body: RegisterRequest): Promise<void> {
    const { data, error } = await api.POST('/api/auth/register', { body })
    if (error) throw error
    user.value = data
  }

  async function logout(): Promise<void> {
    await api.POST('/api/auth/logout')
    user.value = null
    queryClient.clear() // the next user must not see this user's cached data
  }

  return { user, loaded, fetchMe, login, register, logout }
})
