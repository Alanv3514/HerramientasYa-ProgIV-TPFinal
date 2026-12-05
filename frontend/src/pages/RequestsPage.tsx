// Solicitudes recibidas (RF-16, RF-18): el propietario gestiona los alquileres de sus herramientas.
import { useState } from 'react'
import { cambiarEstado, getAlquiler, getAlquileres, type Transicion } from '../api/alquileres'
import { P } from '../api/permisos'
import type { AlquilerListado, EstadoAlquiler } from '../api/types'
import { EmptyState } from '../components/feedback/EmptyState'
import { ErrorMessage } from '../components/feedback/ErrorMessage'
import { Loading } from '../components/feedback/Loading'
import { RentalDetailModal } from '../components/rentals/RentalDetailModal'
import { ConfirmButton } from '../components/ui/ConfirmButton'
import { StatusChip } from '../components/ui/StatusChip'
import { useAuth } from '../context/useAuth'
import { useFetch } from '../hooks/useFetch'
import { formatearFecha, formatearMonto } from '../utils/formato'

const POR_PAGINA = 20 // RNF-07

export function RequestsPage() {
  const { can } = useAuth()
  const [estado, setEstado] = useState<EstadoAlquiler | ''>('SOLICITADO')
  const [pagina, setPagina] = useState(1)
  const [enviando, setEnviando] = useState<number | null>(null) // el alquiler con una acción en camino
  const [actionError, setActionError] = useState<string | null>(null)
  const [abierto, setAbierto] = useState<AlquilerListado | null>(null)

  // Se pide uno más de los que se muestran: si llega, hay página siguiente (como en el catálogo).
  const { data, error, loading, reload } = useFetch(
    () => getAlquileres('propietario', estado, (pagina - 1) * POR_PAGINA, POR_PAGINA + 1),
    [estado, pagina],
  )
  const solicitudes = data?.slice(0, POR_PAGINA) ?? []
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
      <span className="kicker">Propietario</span>
      <h1>Solicitudes recibidas</h1>
      <p className="text-secondary">Confirmá los pedidos de tus herramientas y registrá la entrega y la devolución.</p>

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
          <option value="SOLICITADO">Para responder</option>
          <option value="CONFIRMADO">Pendientes de entrega</option>
          <option value="EN_CURSO">En uso</option>
          <option value="FINALIZADO">Finalizados</option>
          <option value="RECHAZADO">Rechazados</option>
          <option value="CANCELADO">Cancelados</option>
        </select>
      </div>

      <ErrorMessage message={error ?? actionError} />
      {loading && !data && <Loading />}
      {!loading && !error && solicitudes.length === 0 && (
        <EmptyState title="No hay solicitudes con ese estado">
          Cuando alguien pida una de tus herramientas, la vas a ver acá.
        </EmptyState>
      )}

      {solicitudes.length > 0 && (
        <ul className="lista">
          {solicitudes.map((a) => (
            <li key={a.id}>
              <span>
                <strong>{a.herramienta.nombre}</strong><br />
                <span className="text-secondary">
                  {a.otra_parte.nombre} · {formatearFecha(a.fecha_inicio)} al {formatearFecha(a.fecha_fin)} ·{' '}
                  {formatearMonto(a.costo)}
                </span>
              </span>
              <StatusChip estado={a.estado} />
              <div className="row">
                <button type="button" onClick={() => setAbierto(a)}>Ver detalle</button>
                {/* El backend pide gestionar_solicitudes y que la herramienta sea mía: acá solo vienen las mías. */}
                {can(P.GESTIONAR_SOLICITUDES) && a.estado === 'SOLICITADO' && (
                  <>
                    <button type="button" className="btn-primary" disabled={enviando === a.id}
                      onClick={() => accion(a, 'confirmar')}>Confirmar</button>
                    <ConfirmButton label="Rechazar" onConfirm={() => accion(a, 'rechazar')} />
                  </>
                )}
                {can(P.GESTIONAR_SOLICITUDES) && a.estado === 'CONFIRMADO' && (
                  <button type="button" className="btn-primary" disabled={enviando === a.id}
                    onClick={() => accion(a, 'entregar')}>Registrar entrega</button>
                )}
                {can(P.GESTIONAR_SOLICITUDES) && a.estado === 'EN_CURSO' && (
                  // No se puede deshacer: calcula el recargo con la fecha de hoy.
                  <ConfirmButton label="Registrar devolución" onConfirm={() => accion(a, 'devolver')} />
                )}
              </div>
            </li>
          ))}
        </ul>
      )}

      {(pagina > 1 || haySiguiente) && (
        <nav className="paginacion" aria-label="Páginas de solicitudes">
          <button type="button" onClick={() => setPagina(pagina - 1)} disabled={pagina === 1}>Anterior</button>
          <span aria-current="page">Página {pagina}</span>
          <button type="button" onClick={() => setPagina(pagina + 1)} disabled={!haySiguiente}>Siguiente</button>
        </nav>
      )}

      {abierto && <DetailModal alquiler={abierto} onClose={() => setAbierto(null)} />}
    </section>
  )
}

// Pide el detalle recién al abrirlo.
function DetailModal({ alquiler, onClose }: { alquiler: AlquilerListado; onClose: () => void }) {
  const { data, error } = useFetch(() => getAlquiler(alquiler.id), [alquiler.id])
  return <RentalDetailModal alquiler={alquiler} detalle={data} error={error} otraParte="Cliente" onClose={onClose} />
}
