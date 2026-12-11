export type UserRole = 'employee' | 'finance_auditor' | 'administrator'
export type AccountStatus = 'pending' | 'active' | 'disabled'

export interface AuthUser {
  id: string
  full_name: string
  email: string
  status: AccountStatus
  roles: UserRole[]
  created_at: string
}

export interface RegistrationResult {
  user: AuthUser
  message: string
}

export interface LoginResult {
  user: AuthUser
  csrf_token: string
}

export interface AuthContextValue {
  user: AuthUser | null
  loading: boolean
  error: string | null
  login: (email: string, password: string) => Promise<AuthUser>
  register: (fullName: string, email: string, password: string) => Promise<RegistrationResult>
  logout: () => Promise<void>
  clearError: () => void
}
