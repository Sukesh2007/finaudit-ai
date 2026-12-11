import { useState } from 'react'
import type { FormEvent } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth/useAuth'

export default function LoginPage() {
  const { user, login, error, clearError } = useAuth()
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [submitting, setSubmitting] = useState(false)

  if (user?.status === 'active') return <Navigate to="/" replace />

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    clearError()
    setSubmitting(true)
    try {
      const authenticated = await login(email, password)
      if (authenticated.roles.includes('employee')) navigate('/employee', { replace: true })
      else if (authenticated.roles.includes('finance_auditor')) navigate('/auditor', { replace: true })
      else navigate('/administrator', { replace: true })
    } catch {
      // The authentication provider exposes the safe API error to the form.
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <main className="auth-page">
      <section className="auth-card" aria-labelledby="login-title">
        <div className="brand-mark" aria-hidden="true">F</div>
        <p className="eyebrow">FinAudit AI</p>
        <h1 id="login-title">Welcome back</h1>
        <p className="muted">Sign in to continue to your secure workspace.</p>
        <form onSubmit={handleSubmit}>
          <label htmlFor="email">Work email</label>
          <input
            id="email"
            name="email"
            type="email"
            autoComplete="email"
            required
            maxLength={254}
            value={email}
            onChange={(event) => setEmail(event.target.value)}
          />
          <label htmlFor="password">Password</label>
          <input
            id="password"
            name="password"
            type="password"
            autoComplete="current-password"
            required
            value={password}
            onChange={(event) => setPassword(event.target.value)}
          />
          {error && <p className="form-error" role="alert">{error}</p>}
          <button type="submit" className="primary-button" disabled={submitting || !email || !password}>
            {submitting ? 'Signing in…' : 'Sign in'}
          </button>
        </form>
        <p className="form-footer">
          New to FinAudit AI? <Link to="/register">Create an employee account</Link>
        </p>
      </section>
    </main>
  )
}

