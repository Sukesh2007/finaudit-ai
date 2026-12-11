import { Navigate, Outlet } from 'react-router-dom'
import { useAuth } from './useAuth'
import type { UserRole } from './types'

export function ProtectedRoute({ allowedRoles }: { allowedRoles: UserRole[] }) {
  const { user, loading } = useAuth()

  if (loading) return <p className="page-status" role="status">Checking your session…</p>
  if (!user) return <Navigate to="/login" replace />
  if (user.status === 'pending') return <Navigate to="/pending" replace />
  if (user.status !== 'active') return <Navigate to="/unauthorized" replace />
  if (!user.roles.some((role) => allowedRoles.includes(role))) {
    return <Navigate to="/unauthorized" replace />
  }
  return <Outlet />
}

