// Envuelve las rutas que piden una cuenta VALIDADO, como ProtectedRoute pide sesión (RN-10).
// Un usuario PENDIENTE o SUSPENDIDO ve un aviso en lugar de la pantalla, sin que esta llegue a pedir
// datos que la API le negaría con 403. Es experiencia de usuario: el backend lo controla igual.
import { Link, Outlet } from 'react-router-dom'
import { useAuth } from '../../context/useAuth'
import { EmptyState } from '../feedback/EmptyState'

interface Props {
  accion: string // lo que la cuenta todavía no puede hacer, por ejemplo «publicar herramientas»
}

export function ValidatedRoute({ accion }: Props) {
  const { user } = useAuth()

  // ProtectedRoute ya esperó la sesión, así que acá user está cargado.
  if (user && user.estado !== 'VALIDADO') {
    const pendiente = user.estado === 'PENDIENTE'
    return (
      <section className="pagina">
        <EmptyState
          title={pendiente ? 'Tu cuenta todavía no está validada' : 'Tu cuenta está suspendida'}
          headingLevel="h1"
          icon="shield"
          action={<Link to="/herramientas" className="btn btn-primary">Ver el catálogo</Link>}
        >
          {pendiente
            ? `Un administrador tiene que verificar tu carrera y tu legajo. Cuando la valide, vas a poder ${accion}. `
            : `Mientras esté suspendida no podés ${accion}. `}
          Mientras tanto podés buscar herramientas en el catálogo.
        </EmptyState>
      </section>
    )
  }
  return <Outlet />
}
