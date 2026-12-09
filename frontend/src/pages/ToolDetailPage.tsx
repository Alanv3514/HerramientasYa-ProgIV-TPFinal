// Detalle público de una herramienta (RF-14): todo lo que hay que saber antes de pedirla.
// Con las fotos (#43) y la reputación del propietario con sus últimas reseñas (#37).
import { useState } from 'react'
import { Link, useLocation, useNavigate, useParams } from 'react-router-dom'
import { solicitarAlquiler } from '../api/alquileres'
import { ApiError } from '../api/client'
import { getHerramienta } from '../api/herramientas'
import { P } from '../api/permisos'
import type { HerramientaDetalle, RangoOcupado } from '../api/types'
import { getReputacion } from '../api/usuarios'
import { EmptyState } from '../components/feedback/EmptyState'
import { ErrorMessage } from '../components/feedback/ErrorMessage'
import { Loading } from '../components/feedback/Loading'
import { Icon } from '../components/icons/Icon'
import { textosDeCuenta } from '../components/layout/accountTexts'
import { RentalRequestModal } from '../components/rentals/RentalRequestModal'
import { PhotoGallery } from '../components/tools/PhotoGallery'
import { ToolArt } from '../components/tools/ToolArt'
import { toolArtFor } from '../components/tools/toolArtFor'
import { RatingSummary } from '../components/reviews/RatingSummary'
import { ReviewList } from '../components/reviews/ReviewList'
import { useAuth } from '../context/useAuth'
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
        {/* RF-14: las fotos (de 1 a 3). Sin fotos, la misma ilustración que en el catálogo. */}
        <div className="detalle-media">
          <PhotoGallery fotos={h.fotos} nombre={h.nombre} fallback={<ToolArt {...toolArtFor(h.id)} />} />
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
            <RequestAction herramienta={h} />
            <div className="note">
              <Icon name="shield" size={18} />
              <p>La plataforma no cobra nada: el pago y la entrega se acuerdan con quien la publica.</p>
            </div>
          </div>

          <div className="card detalle-propietario">
            <h2>Publicado por</h2>
            <p className="owner-row">
              <span className="owner-avatar" aria-hidden="true">{h.propietario.nombre.slice(0, 1)}</span>
              {/* #36: su reputación completa, en la página pública. */}
              <Link to={`/usuarios/${h.propietario.id}`}><b>{propietario}</b></Link>
              <RatingSummary {...h.reputacion_propietario} />
            </p>
            {h.reputacion_propietario.cantidad > 0 && <OwnerReviews usuarioId={h.propietario.id} />}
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

// #37: las últimas reseñas que recibió como propietario. La reputación es pública (RF-21).
function OwnerReviews({ usuarioId }: { usuarioId: number }) {
  const { data, error } = useFetch(() => getReputacion(usuarioId), [usuarioId])
  const resenas = data?.resenas.filter((r) => r.rol_calificado === 'PROPIETARIO') ?? []
  if (error) return <ErrorMessage message={error} />
  if (resenas.length === 0) return null
  return (
    <>
      <h3>Últimas reseñas</h3>
      <ReviewList resenas={resenas} />
    </>
  )
}

// RF-15: pedir la herramienta. Qué se ve depende de quién mira; el control real lo hace la API.
function RequestAction({ herramienta: h }: { herramienta: HerramientaDetalle }) {
  const { user, isAuthenticated, can, showAllButtons } = useAuth()
  const location = useLocation()
  const navigate = useNavigate()
  const [abierto, setAbierto] = useState(false)
  const [pedida, setPedida] = useState(false)

  if (!isAuthenticated) {
    return (
      <Link to="/login" state={{ from: location.pathname }} className="btn btn-cta btn-block">
        Ingresá para solicitarla
      </Link>
    )
  }
  if (user?.id === h.propietario.id) return <p className="text-secondary">Es una publicación tuya.</p> // RN-01
  if (!can(P.SOLICITAR_ALQUILERES)) return null
  // #103: una cuenta PENDIENTE o SUSPENDIDO recibiría 403 al pedir (RN-10). Se avisa en lugar del botón.
  if (user && user.estado !== 'VALIDADO' && !showAllButtons) {
    const { titulo, detalle } = textosDeCuenta(user.estado, 'pedir herramientas')
    return <p className="text-secondary"><strong>{titulo}.</strong> {detalle}</p>
  }

  async function solicitar(fechaInicio: string, fechaFin: string) {
    await solicitarAlquiler(h.id, fechaInicio, fechaFin) // un 400 o un 409 lo muestra la ventana
    setPedida(true)
  }

  return (
    <>
      <button type="button" className="btn-cta btn-block" onClick={() => setAbierto(true)}>Solicitar alquiler</button>
      {abierto && (
        <RentalRequestModal
          herramienta={{ ...h, propietario: h.propietario.nombre }}
          ocupados={h.ocupados}
          onSubmit={solicitar}
          onClose={() => (pedida ? navigate('/mis-alquileres') : setAbierto(false))}
        />
      )}
    </>
  )
}

// RF-14: los alquileres activos desde hoy, como lista.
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
