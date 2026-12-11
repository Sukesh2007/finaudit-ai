import { useState } from 'react'
import type { FormEvent } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '../auth/useAuth'

export default function RegisterPage() {
  const { register, error, clearError } = useAuth()
  const [fullName, setFullName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [pendingMessage, setPendingMessage] = useState<string | null>(null)

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    clearError()
    setPendingMessage(null)
    if (password.length < 12) return
    setSubmitting(true)
    try {
      const result = await register(fullName, email, password)
      setPendingMessage(result.message)
    } catch {
      // The authentication provider exposes the safe API error to the form.
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <main className="auth-page">
      <section className="auth-card" aria-labelledby="register-title">
        <div className="brand-mark" aria-hidden="true">F</div>
        <p className="eyebrow">FinAudit AI</p>
        <h1 id="register-title">Create an employee account</h1>
        <p className="muted">Employee accounts require approval before access is enabled.</p>
        {pendingMessage ? (
          <div className="notice" role="status">
            <strong>Registration received</strong>
            <p>{pendingMessage}</p>
            <p>Your account has the Employee role and is awaiting administrator approval.</p>
            <Link to="/login">Return to sign in</Link>
          </div>
        ) : (
          <form onSubmit={handleSubmit}>
            <label htmlFor="full-name">Full name</label>
            <input
              id="full-name"
              name="full_name"
              autoComplete="name"
              required
              minLength={2}
              maxLength={160}
              value={fullName}
              onChange={(event) => setFullName(event.target.value)}
            />
            <label htmlFor="register-email">Work email</label>
            <input
              id="register-email"
              name="email"
              type="email"
              autoComplete="email"
              required
              maxLength={254}
              value={email}
              onChange={(event) => setEmail(event.target.value)}
            />
            <label htmlFor="register-password">Password</label>
            <input
              id="register-password"
              name="password"
              type="password"
              autoComplete="new-password"
              required
              minLength={12}
              maxLength={128}
              value={password}
              onChange={(event) => setPassword(event.target.value)}
            />
            <p className="field-hint">Use at least 12 characters. Role assignment is managed by FinAudit AI.</p>
            {error && <p className="form-error" role="alert">{error}</p>}
            <button
              type="submit"
              className="primary-button"
              disabled={submitting || !fullName || !email || password.length < 12}
            >
              {submitting ? 'Creating account…' : 'Create employee account'}
            </button>
          </form>
        )}
        {!pendingMessage && (
          <p className="form-footer">Already registered? <Link to="/login">Sign in</Link></p>
        )}
      </section>
    </main>
  )
}

