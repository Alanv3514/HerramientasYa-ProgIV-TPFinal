// Los alquileres de un usuario (RF-19). Las dos partes ven lo mismo y cambia lo que pueden hacer:
// el cliente sigue sus pedidos y el propietario gestiona los de sus herramientas (RF-16, RF-18).
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { calificar, cambiarEstado, getAlquiler, getAlquileres, type Transicion } from '../api/alquileres'
import { P } from '../api/permisos'
import type { AlquilerListado, EstadoAlquiler } from '../api/types'
import { EmptyState } from '../components/feedback/EmptyState'
import { ErrorMessage } from '../components/feedback/ErrorMessage'
import { Loading } from '../components/feedback/Loading'
import { AccountNotice } from '../components/layout/AccountNotice'
import { RentalDetailModal } from '../components/rentals/RentalDetailModal'
import { RatingModal } from '../components/reviews/RatingModal'
import { RatingSummary } from '../components/reviews/RatingSummary'
import { ConfirmButton } from '../components/ui/ConfirmButton'
import { StatusChip } from '../components/ui/StatusChip'
import { useAuth } from '../context/useAuth'
import { useFetch } from '../hooks/useFetch'
import { formatearFecha, formatearMonto } from '../utils/formato'

const POR_PAGINA = 20 // RNF-07

type Parte = 'cliente' | 'propietario'

const TEXTOS = {
  cliente: {
    kicker: 'Cliente',
    titulo: 'Mis alquileres',
    bajada: 'Seguí tus pedidos, cancelalos si hace falta y calificá al terminar.',
    otraParte: 'Propietario',
    vacio: 'Buscá una herramienta en el catálogo y pedila para las fechas que la necesites.',
    accion: 'gestionar tus alquileres', // para el aviso de cuenta no validada (#103): «vas a poder…» y «no podés…»
  },
  propietario: {
    kicker: 'Propietario',
    titulo: 'Solicitudes recibidas',
    bajada: 'Confirmá los pedidos de tus herramientas y registrá la entrega y la devolución.',
    otraParte: 'Cliente',
    vacio: 'Cuando alguien pida una de tus herramientas, la vas a ver acá.',
    accion: 'gestionar las solicitudes de tus herramientas',
  },
}

export function RentalsPage({ como }: { como: Parte }) {
  const textos = TEXTOS[como]
  // El propietario entra a responder pedidos; el cliente, a ver todo lo suyo.
  const [estado, setEstado] = useState<EstadoAlquiler | ''>(como === 'propietario' ? 'SOLICITADO' : '')
  const [pagina, setPagina] = useState(1)
  const [enviando, setEnviando] = useState<number | null>(null) // el alquiler con una acción en camino
  const [actionError, setActionError] = useState<string | null>(null)
  const [abierto, setAbierto] = useState<AlquilerListado | null>(null)
  const [aCalificar, setACalificar] = useState<AlquilerListado | null>(null)

  // Se pide uno más de los que se muestran: si llega, hay página siguiente (como en el catálogo).
  const { data, error, loading, reload } = useFetch(
    () => getAlquileres(como, estado, (pagina - 1) * POR_PAGINA, POR_PAGINA + 1),
    [como, estado, pagina],
  )
  const alquileres = data?.slice(0, POR_PAGINA) ?? []
  const haySiguiente = (data?.length ?? 0) > POR_PAGINA

  async function accion(alquiler: AlquilerListado, transicion: Transicion) {
    setActionError(null)
    setEnviando(alquiler.id)
    try {
      await cambiarEstado(alquiler.id, transicion)
      // Al devolver, el detalle muestra cómo quedaron el recargo, el depósito y la deuda (RF-18).
      if (transicion === 'devolver') setAbierto(alquiler)
      reload() // al confirmar una, las superpuestas pasan a RECHAZADO (RN-06): se pide todo de nuevo
    } catch (e) {
      setActionError((e as Error).message) // por ejemplo, 409 si las fechas se superponen (RN-04)
    } finally {
      setEnviando(null)
    }
  }

  return (
    <section className="pagina">
      <span className="kicker">{textos.kicker}</span>
      <h1>{textos.titulo}</h1>
      <p className="text-secondary">{textos.bajada}</p>
      {/* #103: la lista se ve, pero las acciones le darían 403 a una cuenta que no está VALIDADO (RN-10). */}
      <AccountNotice accion={textos.accion} />

      <div className="field">
        <label htmlFor="filtro-estado">Estado</label>
        <select
          id="filtro-estado"
          value={estado}
          onChange={(event) => {
            setPagina(1)
            setEstado(event.target.value as EstadoAlquiler | '')
          }}
        >
          <option value="">Todos</option>
          <option value="SOLICITADO">{como === 'propietario' ? 'Para responder' : 'Esperando respuesta'}</option>
          <option value="CONFIRMADO">Pendientes de entrega</option>
          <option value="EN_CURSO">En uso</option>
          <option value="FINALIZADO">Finalizados</option>
          <option value="RECHAZADO">Rechazados</option>
          <option value="CANCELADO">Cancelados</option>
        </select>
      </div>

      <ErrorMessage message={error ?? actionError} />
      {loading && !data && <Loading />}
      {!loading && !error && alquileres.length === 0 && (
        <EmptyState
          title={estado ? 'No hay alquileres con ese estado' : 'Todavía no hay alquileres'}
          action={como === 'cliente' ? <Link to="/herramientas" className="btn btn-primary">Ver el catálogo</Link> : undefined}
        >
          {textos.vacio}
        </EmptyState>
      )}

      {alquileres.length > 0 && (
        <ul className="lista">
          {alquileres.map((a) => (
            <li key={a.id}>
              <span>
                <strong>{a.herramienta.nombre}</strong><br />
                <span className="text-secondary">
                  <Link to={`/usuarios/${a.otra_parte.id}`}>{a.otra_parte.nombre}</Link> <RatingSummary {...a.reputacion_otra_parte} /> ·{' '}
                  {formatearFecha(a.fecha_inicio)} al {formatearFecha(a.fecha_fin)} ·{' '}
                  {formatearMonto(a.costo)}
                </span>
              </span>
              <StatusChip estado={a.estado} />
              <div className="row">
                <button type="button" onClick={() => setAbierto(a)}>Ver detalle</button>
                <Actions
                  alquiler={a}
                  como={como}
                  enviando={enviando === a.id}
                  onAccion={(transicion) => accion(a, transicion)}
                  onCalificar={() => setACalificar(a)}
                />
              </div>
            </li>
          ))}
        </ul>
      )}

      {(pagina > 1 || haySiguiente) && (
        <nav className="paginacion" aria-label="Páginas de alquileres">
          <button type="button" onClick={() => setPagina(pagina - 1)} disabled={pagina === 1}>Anterior</button>
          <span aria-current="page">Página {pagina}</span>
          <button type="button" onClick={() => setPagina(pagina + 1)} disabled={!haySiguiente}>Siguiente</button>
        </nav>
      )}

      {abierto && <DetailModal alquiler={abierto} otraParte={textos.otraParte} onClose={() => setAbierto(null)} />}
      {aCalificar && (
        <RatingModal
          nombre={aCalificar.otra_parte.nombre}
          onSubmit={async (puntaje, comentario) => {
            await calificar(aCalificar.id, puntaje, comentario)
            setACalificar(null)
            reload()
          }}
          onClose={() => setACalificar(null)}
        />
      )}
    </section>
  )
}

interface ActionsProps {
  alquiler: AlquilerListado
  como: Parte
  enviando: boolean
  onAccion: (transicion: Transicion) => void
  onCalificar: () => void
}

// Qué se puede hacer según el estado y quién mira. El backend lo controla igual: acá solo vienen los propios.
function Actions({ alquiler: a, como, enviando, onAccion, onCalificar }: ActionsProps) {
  const { can, user, showAllButtons } = useAuth()
  // #103: sin cuenta VALIDADO no se ofrecen. Con «Mostrar todos los botones» aparecen para ver el 403 de la API.
  if (user?.estado !== 'VALIDADO' && !showAllButtons) return null

  if (a.estado === 'FINALIZADO') {
    if (a.calificado || !can(P.CALIFICAR)) return null // RN-09: una sola vez por parte
    return <button type="button" className="btn-primary" onClick={onCalificar}>Calificar</button>
  }

  if (como === 'cliente') {
    // RN-08: se cancela solo antes de retirar la herramienta.
    if (!can(P.SOLICITAR_ALQUILERES) || !['SOLICITADO', 'CONFIRMADO'].includes(a.estado)) return null
    return <ConfirmButton label="Cancelar pedido" onConfirm={() => onAccion('cancelar')} />
  }

  if (!can(P.GESTIONAR_SOLICITUDES)) return null
  switch (a.estado) {
    case 'SOLICITADO':
      return (
        <>
          <button type="button" className="btn-primary" disabled={enviando}
            onClick={() => onAccion('confirmar')}>Confirmar</button>
          <ConfirmButton label="Rechazar" onConfirm={() => onAccion('rechazar')} />
        </>
      )
    case 'CONFIRMADO':
      return (
        <button type="button" className="btn-primary" disabled={enviando}
          onClick={() => onAccion('entregar')}>Registrar entrega</button>
      )
    case 'EN_CURSO':
      // No se puede deshacer: calcula el recargo con la fecha de hoy.
      return <ConfirmButton label="Registrar devolución" onConfirm={() => onAccion('devolver')} />
    default:
      return null
  }
}

interface DetailModalProps {
  alquiler: AlquilerListado
  otraParte: string
  onClose: () => void
}

// Pide el detalle recién al abrirlo.
function DetailModal({ alquiler, otraParte, onClose }: DetailModalProps) {
  const { data, error } = useFetch(() => getAlquiler(alquiler.id), [alquiler.id])
  return <RentalDetailModal alquiler={alquiler} detalle={data} error={error} otraParte={otraParte} onClose={onClose} />
}
