// Envuelve las rutas que piden una cuenta VALIDADO, como ProtectedRoute pide sesión (RN-10).
// Un usuario PENDIENTE o SUSPENDIDO ve un aviso en lugar de la pantalla, sin que esta llegue a pedir
// datos que la API le negaría con 403. Es experiencia de usuario: el backend lo controla igual.
import { Link, Outlet } from 'react-router-dom'
import { useAuth } from '../../context/useAuth'
import { EmptyState } from '../feedback/EmptyState'
import { textosDeCuenta } from './accountTexts'

interface Props {
  accion: string // lo que la cuenta todavía no puede hacer, por ejemplo «publicar herramientas»
}

export function ValidatedRoute({ accion }: Props) {
  const { user } = useAuth()

  // ProtectedRoute ya esperó la sesión, así que acá user está cargado.
  if (user && user.estado !== 'VALIDADO') {
    const { titulo, detalle } = textosDeCuenta(user.estado, accion)
    return (
      <section className="pagina">
        <EmptyState
          title={titulo}
          headingLevel="h1"
          icon="shield"
          action={<Link to="/herramientas" className="btn btn-primary">Ver el catálogo</Link>}
        >
          {detalle} Mientras tanto podés buscar herramientas en el catálogo.
        </EmptyState>
      </section>
    )
  }
  return <Outlet />
}
