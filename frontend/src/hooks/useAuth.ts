import { useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { axiosInstance } from '@/api/axios'
import { useAuthStore } from '@/app/store'
import { normalizeError } from '@/utils/errorHandler'
import { useToast } from './useToast'
import type { LoginPayload, AuthResponse } from '@/types/auth.types'
import type { SignUpFormData } from '@/schemas/auth.schema'

export function useAuth() {
  const { setToken, clearToken } = useAuthStore()
  const navigate = useNavigate()
  const toast    = useToast()

  const login = useCallback(
    async (payload: LoginPayload) => {
      const { data } = await axiosInstance.post<AuthResponse>('/api/login', payload)
      setToken(data.accessToken)
      navigate('/dashboard', { replace: true })
    },
    [setToken, navigate]
  )

  const signUp = useCallback(
    async (payload: SignUpFormData) => {
      const account = {
        name: payload.name,
        email: payload.email,
        password: payload.password,
        age: payload.age,
      }
      await axiosInstance.post('/api/signup', account)
      toast.success('Account created! Please log in.')
      navigate('/login', { replace: true })
    },
    [navigate, toast]
  )

  const logout = useCallback(() => {
    clearToken()
    navigate('/login', { replace: true })
  }, [clearToken, navigate])

  return { login, signUp, logout, normalizeError }
}