import { cleanup, render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import LoginPage from './LoginPage'

const login = vi.fn()
const clearError = vi.fn()
let authError: string | null = null

vi.mock('../auth/useAuth', () => ({
  useAuth: () => ({
    user: null,
    login,
    error: authError,
    clearError,
  }),
}))

describe('LoginPage', () => {
  afterEach(() => cleanup())

  beforeEach(() => {
    login.mockReset()
    clearError.mockReset()
    authError = null
  })

  it('requires an email and password and uses browser email validation', () => {
    render(
      <MemoryRouter>
        <LoginPage />
      </MemoryRouter>,
    )

    const email = screen.getByLabelText('Work email')
    const password = screen.getByLabelText('Password')
    expect(email).toHaveAttribute('type', 'email')
    expect(email).toBeRequired()
    expect(password).toBeRequired()
    expect(screen.getByRole('button', { name: 'Sign in' })).toBeDisabled()
  })

  it('renders safe login errors returned by the authentication state', () => {
    authError = 'Email or password is incorrect.'
    render(
      <MemoryRouter>
        <LoginPage />
      </MemoryRouter>,
    )

    expect(screen.getByRole('alert')).toHaveTextContent('Email or password is incorrect.')
  })
})

