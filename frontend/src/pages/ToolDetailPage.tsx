// Detalle público de una herramienta (RF-14): todo lo que hay que saber antes de pedirla.
// Hay lugares reservados que se completan en otras tarjetas: fotos (#43), reputación y reseñas (#37),
// y el calendario con el formulario de solicitud (#32).
import { useState } from 'react'
import { Link, useLocation, useParams } from 'react-router-dom'
import { ApiError } from '../api/client'
import { getHerramienta } from '../api/herramientas'
import type { HerramientaDetalle, RangoOcupado } from '../api/types'
import { EmptyState } from '../components/feedback/EmptyState'
import { ErrorMessage } from '../components/feedback/ErrorMessage'
import { Loading } from '../components/feedback/Loading'
import { Icon } from '../components/icons/Icon'
import { ToolArt } from '../components/tools/ToolArt'
import { toolArtFor } from '../components/tools/toolArtFor'
import { useFetch } from '../hooks/useFetch'
import { formatearConservacion, formatearFecha, formatearMonto } from '../utils/formato'

// Cuántas fechas ocupadas se ven antes de «Ver todas»: la lista no tiene un largo fijo.
const OCUPADOS_VISIBLES = 5

// El catálogo manda en el state su URL con filtros y página. Si se entró por un link directo no hay
// state, y se vuelve al catálogo sin filtros. Solo se acepta una URL del catálogo.
function urlDeVuelta(state: unknown): string {
  const volverA = (state as { volverA?: unknown } | null)?.volverA
  return typeof volverA === 'string' && volverA.startsWith('/herramientas') ? volverA : '/herramientas'
}

// Un 404 no es un error de la pantalla: es una herramienta que no existe o está oculta (RF-23).
// Se devuelve null para mostrarlo como «no encontrada»; cualquier otro error sigue de largo.
async function cargarHerramienta(id: number): Promise<HerramientaDetalle | null> {
  try {
    return await getHerramienta(id)
  } catch (e) {
    if (e instanceof ApiError && e.status === 404) return null
    throw e
  }
}

export function ToolDetailPage() {
  const { id } = useParams()
  const location = useLocation()
  const volverA = urlDeVuelta(location.state)

  // /herramientas/abc no existe: ni se pide, porque la API respondería 422 y no 404.
  const herramientaId = Number(id)
  const idValido = Number.isInteger(herramientaId) && herramientaId > 0
  const { data: h, error, loading } = useFetch(
    () => (idValido ? cargarHerramienta(herramientaId) : Promise.resolve(null)),
    [herramientaId],
  )

  const volver = (
    <Link to={volverA} className="btn volver">
      <Icon name="arrow" size={16} />Volver al catálogo
    </Link>
  )

  if (loading) {
    return <section className="pagina"><Loading text="Cargando la herramienta…" /></section>
  }

  if (error) {
    return (
      <section className="pagina">
        {volver}
        <ErrorMessage message={error} />
      </section>
    )
  }

  if (!h) {
    return (
      <section className="pagina">
        <EmptyState
          headingLevel="h1"
          title="No encontramos esta herramienta"
          action={<Link to={volverA} className="btn btn-primary">Volver al catálogo</Link>}
        >
          Puede que el link esté mal escrito o que la publicación ya no esté disponible.
        </EmptyState>
      </section>
    )
  }

  const propietario = `${h.propietario.nombre} ${h.propietario.apellido}`

  return (
    <section className="pagina">
      {volver}

      <div className="detalle">
        {/* #43: acá van las fotos (de 1 a 3). Mientras no haya, la misma ilustración que en el catálogo. */}
        <div className="detalle-media">
          <ToolArt {...toolArtFor(h.id)} />
        </div>

        <header className="detalle-cabecera">
          <span className="kicker">{h.categoria.nombre}</span>
          <h1>{h.nombre}</h1>
          <p className="tool-conservation">Conservación: <b>{formatearConservacion(h.conservacion)}</b></p>
        </header>

        <aside className="detalle-lateral" aria-label="Precio y propietario">
          <div className="card">
            <dl className="summary">
              <div><dt>Precio por día</dt><dd>{formatearMonto(h.precio_dia)}</dd></div>
              <div><dt>Depósito en garantía</dt><dd>{formatearMonto(h.deposito)}</dd></div>
            </dl>
            {/* #32: acá va «Solicitar alquiler», que abre RentalRequestModal con el calendario. */}
            <div className="note">
              <Icon name="shield" size={18} />
              <p>La plataforma no cobra nada: el pago y la entrega se acuerdan con quien la publica.</p>
            </div>
          </div>

          <div className="card detalle-propietario">
            <h2>Publicado por</h2>
            <p className="owner-row">
              <span className="owner-avatar" aria-hidden="true">{h.propietario.nombre.slice(0, 1)}</span>
              <b>{propietario}</b>
            </p>
            {/* #37: reputación y últimas reseñas del propietario (GET /usuarios/{id}/reputacion). */}
            <p className="text-secondary">Todavía no tiene calificaciones.</p>
          </div>
        </aside>

        <div className="detalle-info">
          <h2>Descripción</h2>
          <p className="detalle-texto">{h.descripcion}</p>

          {h.materias && (
            <>
              <h2>Materias</h2>
              <p className="detalle-texto">{h.materias}</p>
            </>
          )}

          <h2>Carreras</h2>
          <ul className="detalle-etiquetas">
            {h.carreras.map((c) => <li key={c.id}><Icon name="cap" size={15} />{c.nombre}</li>)}
          </ul>

          <h2 id="ocupados-titulo">Fechas ocupadas</h2>
          <OccupiedDates ocupados={h.ocupados} />
        </div>
      </div>
    </section>
  )
}

// RF-14: los alquileres activos desde hoy, como lista. El calendario visual llega con #32.
// Pueden ser muchos: se ven los primeros y el resto con «Ver todas», así el largo no desarma la pantalla.
function OccupiedDates({ ocupados }: { ocupados: RangoOcupado[] }) {
  const [todas, setTodas] = useState(false)

  if (ocupados.length === 0) {
    return <p className="text-secondary">No tiene fechas ocupadas: está libre desde hoy.</p>
  }

  const visibles = todas ? ocupados : ocupados.slice(0, OCUPADOS_VISIBLES)

  return (
    <>
      <ul className="lista detalle-ocupados" aria-labelledby="ocupados-titulo">
        {visibles.map((o) => (
          <li key={`${o.fecha_inicio}-${o.fecha_fin}`}>
            <Icon name="calendar" size={16} />
            <span>
              {o.fecha_inicio === o.fecha_fin
                ? formatearFecha(o.fecha_inicio)
                : `${formatearFecha(o.fecha_inicio)} al ${formatearFecha(o.fecha_fin)}`}
            </span>
          </li>
        ))}
      </ul>
      {ocupados.length > OCUPADOS_VISIBLES && (
        <button type="button" className="detalle-ver-mas" aria-expanded={todas} onClick={() => setTodas(!todas)}>
          {todas ? 'Ver menos' : `Ver todas (${ocupados.length})`}
        </button>
      )}
    </>
  )
}
