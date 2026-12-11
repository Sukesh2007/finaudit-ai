import axios from 'axios'
import { useCallback, useEffect, useMemo, useState } from 'react'
import type { ReactNode } from 'react'
import api, { ensureCsrfToken, updateCsrfToken } from '../api/client'
import { AuthContext } from './context'
import type { AuthContextValue, AuthUser, LoginResult, RegistrationResult } from './types'

function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const detail: unknown = error.response?.data?.detail
    if (typeof detail === 'string') return detail
    if (detail && typeof detail === 'object' && 'message' in detail) {
      return String(detail.message)
    }
    return 'The request could not be completed. Please try again.'
  }
  return error instanceof Error ? error.message : 'An unexpected error occurred.'
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let active = true
    void (async () => {
      try {
        await ensureCsrfToken()
        const response = await api.get<AuthUser>('/auth/me')
        if (active) setUser(response.data)
      } catch {
        if (active) setUser(null)
      } finally {
        if (active) setLoading(false)
      }
    })()
    return () => {
      active = false
    }
  }, [])

  const login = useCallback(async (email: string, password: string) => {
    setError(null)
    try {
      const { data } = await api.post<LoginResult>('/auth/login', { email, password })
      updateCsrfToken(data.csrf_token)
      setUser(data.user)
      return data.user
    } catch (requestError) {
      const message = getErrorMessage(requestError)
      setError(message)
      throw new Error(message)
    }
  }, [])

  const register = useCallback(async (fullName: string, email: string, password: string) => {
    setError(null)
    try {
      const { data } = await api.post<RegistrationResult>('/auth/register', {
        full_name: fullName,
        email,
        password,
      })
      return data
    } catch (requestError) {
      const message = getErrorMessage(requestError)
      setError(message)
      throw new Error(message)
    }
  }, [])

  const logout = useCallback(async () => {
    setError(null)
    try {
      await api.post('/auth/logout')
    } finally {
      setUser(null)
      updateCsrfToken(null)
    }
  }, [])

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      loading,
      error,
      login,
      register,
      logout,
      clearError: () => setError(null),
    }),
    [user, loading, error, login, register, logout],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

