import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import RegisterPage from './RegisterPage'

const register = vi.fn()
const clearError = vi.fn()

vi.mock('../auth/useAuth', () => ({
  useAuth: () => ({
    register,
    error: null,
    clearError,
  }),
}))

describe('RegisterPage', () => {
  afterEach(() => cleanup())

  beforeEach(() => {
    register.mockReset()
    clearError.mockReset()
  })

  it('requires a 12-character password before enabling submission', () => {
    render(
      <MemoryRouter>
        <RegisterPage />
      </MemoryRouter>,
    )

    fireEvent.change(screen.getByLabelText('Full name'), { target: { value: 'Avery Employee' } })
    fireEvent.change(screen.getByLabelText('Work email'), { target: { value: 'avery@example.com' } })
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'short' } })

    expect(screen.getByRole('button', { name: 'Create employee account' })).toBeDisabled()
    expect(register).not.toHaveBeenCalled()
  })

  it('shows the pending approval message after successful registration', async () => {
    register.mockResolvedValue({
      message: 'Registration received. Your account is pending approval.',
      user: { status: 'pending', roles: ['employee'] },
    })
    render(
      <MemoryRouter>
        <RegisterPage />
      </MemoryRouter>,
    )

    fireEvent.change(screen.getByLabelText('Full name'), { target: { value: 'Avery Employee' } })
    fireEvent.change(screen.getByLabelText('Work email'), { target: { value: 'avery@example.com' } })
    fireEvent.change(screen.getByLabelText('Password'), {
      target: { value: 'A secure sample passphrase' },
    })
    fireEvent.click(screen.getByRole('button', { name: 'Create employee account' }))

    await waitFor(() => expect(screen.getByRole('status')).toHaveTextContent('pending approval'))
    expect(register).toHaveBeenCalledWith(
      'Avery Employee',
      'avery@example.com',
      'A secure sample passphrase',
    )
  })
})

