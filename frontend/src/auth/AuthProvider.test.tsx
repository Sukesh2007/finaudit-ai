import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import api, { ensureCsrfToken, updateCsrfToken } from '../api/client'
import { AuthProvider } from './AuthContext'
import { useAuth } from './useAuth'

vi.mock('../api/client', () => ({
  default: { get: vi.fn(), post: vi.fn() },
  ensureCsrfToken: vi.fn(),
  updateCsrfToken: vi.fn(),
}))

const testUser = {
  id: 'user-id',
  full_name: 'Avery Employee',
  email: 'avery@example.com',
  status: 'active' as const,
  roles: ['employee' as const],
  created_at: '2026-01-01T00:00:00Z',
}

function AuthHarness() {
  const { user, loading, login, logout, error } = useAuth()
  return (
    <div>
      <p role="status">{loading ? 'loading' : user?.email ?? 'signed out'}</p>
      {error && <p role="alert">{error}</p>}
      <button onClick={() => void login('avery@example.com', 'A secure sample passphrase').catch(() => {})}>
        Sign in test
      </button>
      <button onClick={() => void logout()}>Sign out test</button>
    </div>
  )
}

describe('AuthProvider', () => {
  beforeEach(() => {
    vi.mocked(ensureCsrfToken).mockResolvedValue('test-csrf-token')
    vi.mocked(updateCsrfToken).mockReset()
    vi.mocked(api.get).mockRejectedValue(
      Object.assign(new Error('Unauthenticated'), {
        isAxiosError: true,
        response: { data: { detail: 'Authentication required.' } },
      }),
    )
    vi.mocked(api.post).mockReset()
  })

  afterEach(() => cleanup())

  it('initializes from /auth/me, logs in, and logs out without browser token storage', async () => {
    render(
      <AuthProvider>
        <AuthHarness />
      </AuthProvider>,
    )

    await waitFor(() => expect(screen.getByRole('status')).toHaveTextContent('signed out'))
    expect(api.get).toHaveBeenCalledWith('/auth/me')

    vi.mocked(api.post).mockResolvedValueOnce({
      data: { user: testUser, csrf_token: 'rotated-csrf-token' },
    } as never)
    fireEvent.click(screen.getByRole('button', { name: 'Sign in test' }))
    await waitFor(() =>
      expect(screen.getByRole('status')).toHaveTextContent('avery@example.com'),
    )
    expect(updateCsrfToken).toHaveBeenCalledWith('rotated-csrf-token')

    vi.mocked(api.post).mockResolvedValueOnce({ data: null } as never)
    fireEvent.click(screen.getByRole('button', { name: 'Sign out test' }))
    await waitFor(() => expect(screen.getByRole('status')).toHaveTextContent('signed out'))
    expect(updateCsrfToken).toHaveBeenLastCalledWith(null)
    expect(window.localStorage.length).toBe(0)
    expect(window.sessionStorage.length).toBe(0)
  })

  it('surfaces a safe API error when login fails', async () => {
    render(
      <AuthProvider>
        <AuthHarness />
      </AuthProvider>,
    )
    await waitFor(() => expect(screen.getByRole('status')).toHaveTextContent('signed out'))
    vi.mocked(api.post).mockRejectedValueOnce(
      Object.assign(new Error('Unauthorized'), {
        isAxiosError: true,
        response: { data: { detail: 'Email or password is incorrect.' } },
      }),
    )

    fireEvent.click(screen.getByRole('button', { name: 'Sign in test' }))

    await waitFor(() =>
      expect(screen.getByRole('alert')).toHaveTextContent('Email or password is incorrect.'),
    )
  })
})

