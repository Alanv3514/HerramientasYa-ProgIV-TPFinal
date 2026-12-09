import { createContext, useContext } from 'react'
import type { Permiso } from '../api/permisos'
import type { Me } from '../api/types'

// Lo que cualquier componente puede saber de la sesión (paso 9 de la guía).
export interface AuthContextValue {
  user: Me | null
  permissions: string[]
  isAuthenticated: boolean
  loadingSession: boolean
  sessionMessage: string | null
  login: (email: string, password: string) => Promise<void>
  loginWithToken: (token: string) => void
  logout: () => void
  refreshSession: () => Promise<void>
  can: (permission: Permiso) => boolean
  showAllButtons: boolean // paso 12: para demostrar que el backend protege
  setShowAllButtons: (value: boolean) => void
}

export const AuthContext = createContext<AuthContextValue | null>(null)

export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) throw new Error('useAuth se usa dentro de <AuthProvider>')
  return context
}
