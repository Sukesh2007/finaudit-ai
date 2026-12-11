import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { AuthProvider } from './auth/AuthContext'
import { useAuth } from './auth/useAuth'
import { ProtectedRoute } from './auth/ProtectedRoute'
import type { UserRole } from './auth/types'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import { PendingPage, UnauthorizedPage, WorkspacePlaceholder } from './pages/StatusPages'

function HomeRedirect() {
  const { user, loading } = useAuth()
  if (loading) return <p className="page-status" role="status">Checking your session…</p>
  if (!user) return <Navigate to="/login" replace />
  if (user.roles.includes('employee')) return <Navigate to="/employee" replace />
  if (user.roles.includes('finance_auditor')) return <Navigate to="/auditor" replace />
  return <Navigate to="/administrator" replace />
}

function RoleRoute({ role, title }: { role: UserRole; title: string }) {
  return <WorkspacePlaceholder role={role} title={title} />
}

function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<HomeRedirect />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route path="/pending" element={<PendingPage />} />
      <Route path="/unauthorized" element={<UnauthorizedPage />} />
      <Route element={<ProtectedRoute allowedRoles={['employee']} />}>
        <Route path="/employee" element={<RoleRoute role="employee" title="Employee workspace" />} />
      </Route>
      <Route element={<ProtectedRoute allowedRoles={['finance_auditor']} />}>
        <Route path="/auditor" element={<RoleRoute role="finance_auditor" title="Auditor workspace" />} />
      </Route>
      <Route element={<ProtectedRoute allowedRoles={['administrator']} />}>
        <Route
          path="/administrator"
          element={<RoleRoute role="administrator" title="Administrator workspace" />}
        />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </BrowserRouter>
  )
}

