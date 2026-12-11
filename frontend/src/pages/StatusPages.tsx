import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth/useAuth'
import type { UserRole } from '../auth/types'

export function PendingPage() {
  return (
    <main className="status-page">
      <div className="status-card">
        <span className="status-icon" aria-hidden="true">…</span>
        <p className="eyebrow">Account review</p>
        <h1>Approval pending</h1>
        <p>Your employee account is awaiting administrator approval. Protected features remain unavailable until it is active.</p>
        <Link to="/login">Return to sign in</Link>
      </div>
    </main>
  )
}

export function UnauthorizedPage() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  async function handleLogout() {
    await logout()
    navigate('/login', { replace: true })
  }

  return (
    <main className="status-page">
      <div className="status-card">
        <span className="status-icon" aria-hidden="true">!</span>
        <p className="eyebrow">Access restricted</p>
        <h1>You don’t have access to this area</h1>
        <p>Your signed-in account does not have the role required for this page.</p>
        <div className="status-actions">
          {user && <RoleHome roles={user.roles} />}
          <button className="secondary-button" onClick={() => void handleLogout()}>Sign out</button>
        </div>
      </div>
    </main>
  )
}

export function RoleHome({ roles }: { roles: UserRole[] }) {
  if (roles.includes('employee')) return <Link to="/employee">Employee workspace</Link>
  if (roles.includes('finance_auditor')) return <Link to="/auditor">Auditor workspace</Link>
  if (roles.includes('administrator')) return <Link to="/administrator">Administrator workspace</Link>
  return null
}

export function WorkspacePlaceholder({ role, title }: { role: UserRole; title: string }) {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  async function handleLogout() {
    await logout()
    navigate('/login', { replace: true })
  }

  return (
    <main className="workspace-page">
      <header className="workspace-header">
        <div>
          <p className="eyebrow">FinAudit AI · {role.replace('_', ' ')}</p>
          <h1>{title}</h1>
          <p className="muted">Authentication is verified. This is a minimal Phase 2 route check.</p>
        </div>
        <button className="secondary-button" onClick={() => void handleLogout()}>Sign out</button>
      </header>
      <section className="workspace-card">
        <div className="avatar">{user?.full_name.slice(0, 1).toUpperCase()}</div>
        <div>
          <h2>{user?.full_name}</h2>
          <p>{user?.email}</p>
          <p className="role-pill">{user?.roles.join(', ')}</p>
        </div>
      </section>
      <p className="phase-note">Protected placeholder only. Expense and audit features are not part of Phase 2.</p>
    </main>
  )
}

