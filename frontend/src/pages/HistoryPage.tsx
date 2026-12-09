// Historial e ingresos (RF-22): los alquileres terminados, como propietario o como cliente, con el total.
// La pestaña vive en la URL (?como=): recargar o compartir el link mantiene lo que se estaba mirando.
import { Link, useSearchParams } from 'react-router-dom'
import { getMiHistorial } from '../api/historial'
import { P } from '../api/permisos'
import { EmptyState } from '../components/feedback/EmptyState'
import { ErrorMessage } from '../components/feedback/ErrorMessage'
import { Loading } from '../components/feedback/Loading'
import { useAuth } from '../context/useAuth'
import { useFetch } from '../hooks/useFetch'
import { formatearFecha, formatearMonto } from '../utils/formato'

const POR_PAGINA = 20 // RNF-07

type Como = 'propietario' | 'cliente'

const TEXTOS: Record<Como, { pestana: string; total: string; otraParte: string; vacio: string }> = {
  propietario: {
    pestana: 'Como propietario',
    total: 'Ingresos',
    otraParte: 'Cliente',
    vacio: 'Cuando registres la devolución de una herramienta que alquilaste, va a aparecer acá.',
  },
  cliente: {
    pestana: 'Como cliente',
    total: 'Gastado',
    otraParte: 'Propietario',
    vacio: 'Cuando devuelvas una herramienta que alquilaste, va a aparecer acá.',
  },
}

export function HistoryPage() {
  const { can } = useAuth()
  const [params, setParams] = useSearchParams()
  // Sin ?como=, la pestaña del rol que tiene: si publica, lo primero son sus ingresos.
  const porDefecto: Como = can(P.PUBLICAR_HERRAMIENTAS) ? 'propietario' : 'cliente'
  const como: Como = params.get('como') === 'cliente' || params.get('como') === 'propietario'
    ? (params.get('como') as Como)
    : porDefecto
  const pagina = Math.max(1, Number(params.get('pagina')) || 1)
  const textos = TEXTOS[como]

  const { data, error, loading } = useFetch(
    () => getMiHistorial(como, (pagina - 1) * POR_PAGINA, POR_PAGINA),
    [como, pagina],
  )
  const paginas = Math.max(1, Math.ceil((data?.cantidad ?? 0) / POR_PAGINA))

  return (
    <section className="pagina">
      <span className="kicker">Mi cuenta</span>
      <h1>Historial</h1>
      <nav className="row pagina-acciones" aria-label="Historial como">
        {(['propietario', 'cliente'] as Como[]).map((c) => (
          <button
            key={c}
            type="button"
            className={c === como ? 'btn btn-primary' : 'btn'}
            aria-pressed={c === como}
            onClick={() => setParams({ como: c })}
          >
            {TEXTOS[c].pestana}
          </button>
        ))}
      </nav>

      <ErrorMessage message={error} />
      {loading && !data && <Loading />}

      {data && (
        <dl className="summary">
          {/* El total es de todos los alquileres terminados, no solo de esta página. Sin el depósito, que se devuelve. */}
          <div><dt>{textos.total}</dt><dd>{formatearMonto(data.total)}</dd></div>
          <div><dt>Alquileres terminados</dt><dd>{data.cantidad}</dd></div>
        </dl>
      )}

      {data && data.alquileres.length === 0 && (
        <EmptyState title="Todavía no hay alquileres terminados" icon="clock">{textos.vacio}</EmptyState>
      )}

      {data && data.alquileres.length > 0 && (
        <table className="tabla">
          <caption className="sr-only">Alquileres terminados {textos.pestana.toLowerCase()}</caption>
          <thead>
            <tr>
              <th scope="col">Herramienta</th>
              <th scope="col">{textos.otraParte}</th>
              <th scope="col">Período</th>
              <th scope="col">Devolución</th>
              <th scope="col" className="numero">Costo</th>
              <th scope="col" className="numero">Recargo</th>
            </tr>
          </thead>
          <tbody>
            {data.alquileres.map((a) => (
              <tr key={a.id}>
                {/* data-label: en el celular cada fila es una tarjeta y la celda dice qué es. */}
                <td data-label="Herramienta"><strong>{a.herramienta.nombre}</strong></td>
                <td data-label={textos.otraParte}><Link to={`/usuarios/${a.otra_parte.id}`}>{a.otra_parte.nombre}</Link></td>
                <td data-label="Período">
                  {formatearFecha(a.fecha_inicio)} al {formatearFecha(a.fecha_fin)} ({a.dias} {a.dias === 1 ? 'día' : 'días'})
                </td>
                <td data-label="Devolución">{formatearFecha(a.fecha_devolucion)}</td>
                <td data-label="Costo" className="numero">{formatearMonto(a.costo)}</td>
                <td data-label="Recargo" className="numero">{Number(a.recargo) > 0 ? formatearMonto(a.recargo) : '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {paginas > 1 && (
        <nav className="paginacion" aria-label="Páginas del historial">
          <button type="button" onClick={() => setParams({ como, pagina: String(pagina - 1) })} disabled={pagina === 1}>
            Anterior
          </button>
          <span aria-current="page">Página {pagina} de {paginas}</span>
          <button type="button" onClick={() => setParams({ como, pagina: String(pagina + 1) })} disabled={pagina >= paginas}>
            Siguiente
          </button>
        </nav>
      )}
    </section>
  )
}
