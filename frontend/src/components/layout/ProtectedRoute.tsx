// Envuelve las rutas privadas (paso 9 de la guía): sin sesión, al login.
import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../../context/useAuth'
import { Loading } from '../feedback/Loading'

export function ProtectedRoute() {
  const { isAuthenticated, loadingSession } = useAuth()
  const location = useLocation()

  // `from` le dice al login a qué pantalla volver después de ingresar (#17).
  if (!isAuthenticated) return <Navigate to="/login" replace state={{ from: location.pathname }} />
  if (loadingSession) {
    return (
      <section className="pagina">
        <Loading text="Cargando sesión…" />
      </section>
    )
  }
  return <Outlet /> // acá se dibuja la ruta hija
}
