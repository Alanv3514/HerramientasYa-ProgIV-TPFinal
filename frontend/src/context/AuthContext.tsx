import { useCallback, useEffect, useState } from 'react'
import type { ReactNode } from 'react'
import * as authApi from '../api/auth'
import { setUnauthorizedHandler } from '../api/client'
import type { Permiso } from '../api/permisos'
import type { Me } from '../api/types'
import { getMe } from '../api/usuarios'
import { AuthContext } from './useAuth'

// El JWT solo trae el email. Quién soy y qué puedo hacer se le pide a la API.
// Cambio respecto de la cátedra: GET /me ya trae roles y permisos (1 pedido en lugar de 2 + N, RNF-09).
async function fetchSession() {
  const user = await getMe()
  return { user, permissions: user.permisos }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  // El token queda en localStorage: por eso recargar la página no cierra la sesión.
  const [token, setToken] = useState(() => localStorage.getItem('token'))
  const [user, setUser] = useState<Me | null>(null)
  const [permissions, setPermissions] = useState<string[]>([])
  const [sessionMessage, setSessionMessage] = useState<string | null>(null)
  const [showAllButtons, setShowAllButtons] = useState(false)

  const logout = useCallback(() => {
    localStorage.removeItem('token')
    setToken(null)
    setUser(null)
    setPermissions([])
    setShowAllButtons(false)
  }, [])

  // apiFetch llama a esto cuando la API responde 401 a un pedido con token: la sesión venció.
  useEffect(() => {
    setUnauthorizedHandler(() => {
      logout()
      setSessionMessage('Tu sesión venció. Volvé a ingresar.')
    })
  }, [logout])

  // Corre al iniciar sesión y al recargar la página con un token guardado.
  useEffect(() => {
    if (!token) return
    fetchSession()
      .then((session) => {
        setUser(session.user)
        setPermissions(session.permissions)
      })
      .catch((e: Error) => {
        logout()
        // Si fue un 401, el handler de arriba ya dejó "Tu sesión venció": no se pisa.
        setSessionMessage((current) => current ?? e.message)
      })
  }, [token, logout])

  async function login(email: string, password: string) {
    const { token: newToken } = await authApi.login(email, password)
    loginWithToken(newToken)
  }

  // También la usa restablecer la contraseña (#129): la API ya devuelve el token y se entra directo.
  function loginWithToken(newToken: string) {
    setSessionMessage(null)
    localStorage.setItem('token', newToken)
    setToken(newToken) // cambia el token → corre el useEffect de arriba
  }

  // Después de sumar un rol en el perfil (RF-03) se vuelven a pedir los permisos.
  async function refreshSession() {
    const session = await fetchSession()
    setUser(session.user)
    setPermissions(session.permissions)
  }

  const value = {
    user,
    permissions,
    isAuthenticated: token !== null,
    loadingSession: token !== null && user === null,
    sessionMessage,
    login,
    loginWithToken,
    logout,
    refreshSession,
    // Ocultar no es proteger (paso 12): can() es experiencia de usuario, el control real lo hace la API.
    can: (permission: Permiso) => showAllButtons || permissions.includes(permission),
    showAllButtons,
    setShowAllButtons,
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
