// Panel de administración (#41): usuarios, categorías, carreras y publicaciones en una sola sección.
// Cada pestaña aparece solo con su permiso. Ocultar no es proteger: la API responde 403 igual.
import { useState } from 'react'
import { borrarCarrera, crearCarrera, editarCarrera, getCarreras } from '../api/carreras'
import { borrarCategoria, crearCategoria, editarCategoria, getCategorias } from '../api/categorias'
import { P, type Permiso } from '../api/permisos'
import { ItemsPanel } from '../components/admin/ItemsPanel'
import { ModerationPanel } from '../components/admin/ModerationPanel'
import { UsersPanel } from '../components/admin/UsersPanel'
import { EmptyState } from '../components/feedback/EmptyState'
import { useAuth } from '../context/useAuth'

type Seccion = 'usuarios' | 'categorias' | 'carreras' | 'publicaciones'

const SECCIONES: { id: Seccion; titulo: string; permiso: Permiso }[] = [
  { id: 'usuarios', titulo: 'Usuarios', permiso: P.VALIDAR_USUARIOS },
  { id: 'categorias', titulo: 'Categorías', permiso: P.GESTIONAR_CATEGORIAS },
  { id: 'carreras', titulo: 'Carreras', permiso: P.GESTIONAR_CARRERAS },
  { id: 'publicaciones', titulo: 'Publicaciones', permiso: P.MODERAR_HERRAMIENTAS },
]

export function AdminPage() {
  const { can } = useAuth()
  const visibles = SECCIONES.filter((s) => can(s.permiso))
  const [elegida, setElegida] = useState<Seccion | null>(null)
  const actual = visibles.find((s) => s.id === elegida) ?? visibles[0]

  if (!actual) {
    return (
      <section className="pagina">
        <EmptyState title="No tenés acceso a la administración" icon="shield" headingLevel="h1">
          Esta sección es solo para el administrador.
        </EmptyState>
      </section>
    )
  }

  return (
    <section className="pagina">
      <span className="kicker">Administración</span>
      <h1>{actual.titulo}</h1>
      <nav className="row pagina-acciones" aria-label="Secciones de administración">
        {visibles.map((s) => (
          <button
            key={s.id}
            type="button"
            className={s.id === actual.id ? 'btn btn-primary' : 'btn'}
            aria-pressed={s.id === actual.id}
            onClick={() => setElegida(s.id)}
          >
            {s.titulo}
          </button>
        ))}
      </nav>

      {/* key: al cambiar de pestaña, la sección arranca de cero (filtros, página y mensajes). */}
      {actual.id === 'usuarios' && <UsersPanel key="usuarios" />}
      {actual.id === 'categorias' && (
        <ItemsPanel
          key="categorias"
          nombre="categoría"
          conDescripcion
          maxNombre={60}
          ejemplo="Ej.: Medición"
          cargar={getCategorias}
          crear={crearCategoria}
          editar={editarCategoria}
          borrar={borrarCategoria}
        />
      )}
      {actual.id === 'carreras' && (
        <ItemsPanel
          key="carreras"
          nombre="carrera"
          maxNombre={80}
          ejemplo="Ej.: Ingeniería Mecánica"
          cargar={getCarreras}
          crear={(datos) => crearCarrera(datos.nombre)}
          editar={(id, datos) => editarCarrera(id, datos.nombre)}
          borrar={borrarCarrera}
        />
      )}
      {actual.id === 'publicaciones' && <ModerationPanel key="publicaciones" />}
    </section>
  )
}
