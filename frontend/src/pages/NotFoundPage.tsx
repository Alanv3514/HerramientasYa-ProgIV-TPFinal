// Cualquier URL que no tenga pantalla. También cubre las rutas del menú que todavía no se hicieron.
import { Link } from 'react-router-dom'
import { EmptyState } from '../components/feedback/EmptyState'

export function NotFoundPage() {
  return (
    <section className="pagina">
      <EmptyState
        headingLevel="h1"
        title="No encontramos esta página"
        action={<Link to="/" className="btn btn-primary">Volver al inicio</Link>}
      >
        Puede que el link esté mal escrito o que la pantalla todavía no exista.
      </EmptyState>
    </section>
  )
}
