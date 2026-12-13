import type { AxiosError, InternalAxiosRequestConfig } from 'axios'
import { axiosInstance } from './axios'
import { useAuthStore } from '@/app/store'

export function setupInterceptors() {
  axiosInstance.interceptors.request.use(
    (config: InternalAxiosRequestConfig) => {
      const token = useAuthStore.getState().accessToken
      if (token) {
        config.headers.Authorization = `Bearer ${token}`
      }
      return config
    },
    (error: unknown) => Promise.reject(error)
  )

  axiosInstance.interceptors.response.use(
    (response) => response,
    async (error: AxiosError) => {
      const requestUrl = error.config?.url ?? ''
      const isAuthRequest =
        requestUrl === '/api/login' || requestUrl === '/api/signup'
      if (error.response?.status === 401 && !isAuthRequest) {
        useAuthStore.getState().clearToken()
        window.location.replace('/login')
      }

      return Promise.reject(error)
    }
  )
}