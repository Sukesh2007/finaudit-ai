import { cleanup, render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { ProtectedRoute } from './ProtectedRoute'

let authState: {
  user: { status: 'active'; roles: ('employee' | 'finance_auditor' | 'administrator')[] } | null
  loading: boolean
}

vi.mock('./useAuth', () => ({
  useAuth: () => authState,
}))

function renderProtected(path: string, roles: ('employee' | 'finance_auditor' | 'administrator')[]) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <Routes>
        <Route path="/login" element={<p>Login page</p>} />
        <Route path="/unauthorized" element={<p>Unauthorized page</p>} />
        <Route element={<ProtectedRoute allowedRoles={roles} />}>
          <Route path="/protected" element={<p>Protected content</p>} />
        </Route>
      </Routes>
    </MemoryRouter>,
  )
}

describe('ProtectedRoute', () => {
  afterEach(() => cleanup())

  it('redirects an unauthenticated user to login', () => {
    authState = { user: null, loading: false }
    renderProtected('/protected', ['employee'])

    expect(screen.getByText('Login page')).toBeInTheDocument()
  })

  it('denies a signed-in user whose role is not allowed', () => {
    authState = { user: { status: 'active', roles: ['employee'] }, loading: false }
    renderProtected('/protected', ['administrator'])

    expect(screen.getByText('Unauthorized page')).toBeInTheDocument()
  })

  it('renders the protected content for an allowed role', () => {
    authState = { user: { status: 'active', roles: ['finance_auditor'] }, loading: false }
    renderProtected('/protected', ['finance_auditor'])

    expect(screen.getByText('Protected content')).toBeInTheDocument()
  })
})

