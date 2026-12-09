// Publicaciones (RF-23): el ADMIN oculta una herramienta con motivo y la vuelve a mostrar.
// La lista trae también las ocultas, que no aparecen en el catálogo.
import { type FormEvent, useState } from 'react'
import { Link } from 'react-router-dom'
import { getParaModerar, moderarHerramienta } from '../../api/herramientas'
import type { HerramientaModerada } from '../../api/types'
import { useFetch } from '../../hooks/useFetch'
import { EmptyState } from '../feedback/EmptyState'
import { ErrorMessage } from '../feedback/ErrorMessage'
import { Loading } from '../feedback/Loading'
import { StatusChip } from '../ui/StatusChip'
import { ReasonAction } from './ReasonAction'

const POR_PAGINA = 20 // RNF-07

export function ModerationPanel() {
  const [oculta, setOculta] = useState<'' | 'true' | 'false'>('')
  const [texto, setTexto] = useState('') // lo que se escribe
  const [q, setQ] = useState('') // lo que se busca, al enviar el formulario
  const [pagina, setPagina] = useState(1)
  const [abierta, setAbierta] = useState<number | null>(null)
  const [enviando, setEnviando] = useState<number | null>(null)
  const [aviso, setAviso] = useState<{ id: number; ok: boolean; texto: string } | null>(null)

  const { data, error, loading, reload } = useFetch(
    () => getParaModerar(oculta, q, (pagina - 1) * POR_PAGINA, POR_PAGINA + 1),
    [oculta, q, pagina],
  )
  const herramientas = data?.slice(0, POR_PAGINA) ?? []
  const haySiguiente = (data?.length ?? 0) > POR_PAGINA

  function buscar(event: FormEvent) {
    event.preventDefault()
    setPagina(1)
    setQ(texto.trim())
  }

  async function moderar(h: HerramientaModerada, ocultar: boolean, motivo?: string) {
    setAbierta(null)
    setAviso(null)
    setEnviando(h.id)
    try {
      await moderarHerramienta(h.id, ocultar, motivo)
      const resultado = ocultar ? 'quedó oculta: ya no aparece en el catálogo' : 'vuelve a aparecer en el catálogo'
      setAviso({ id: h.id, ok: true, texto: `«${h.nombre}» ${resultado}.` })
      reload()
    } catch (e) {
      setAviso({ id: h.id, ok: false, texto: (e as Error).message })
    } finally {
      setEnviando(null)
    }
  }

  return (
    <>
      <form className="form-grid" onSubmit={buscar} role="search">
        <div className="field">
          <label htmlFor="moderacion-q">Nombre</label>
          <input id="moderacion-q" type="search" value={texto} placeholder="Ej.: taladro"
            onChange={(event) => setTexto(event.target.value)} />
        </div>
        <div className="field">
          <label htmlFor="moderacion-oculta">Visibilidad</label>
          <select
            id="moderacion-oculta"
            value={oculta}
            onChange={(event) => {
              setPagina(1)
              setOculta(event.target.value as '' | 'true' | 'false')
            }}
          >
            <option value="">Todas</option>
            <option value="false">Visibles</option>
            <option value="true">Ocultas</option>
          </select>
        </div>
        <div className="row">
          <button type="submit" className="btn btn-primary">Buscar</button>
        </div>
      </form>

      <ErrorMessage message={error} />
      {loading && !data && <Loading />}
      {!loading && !error && herramientas.length === 0 && (
        <EmptyState title="No hay publicaciones con esos filtros" icon="tool">
          {pagina > 1 ? 'Volvé a la página anterior.' : 'Probá con otro nombre o con otra visibilidad.'}
        </EmptyState>
      )}

      {herramientas.length > 0 && (
        <ul className="lista">
          {herramientas.map((h) => (
            <li key={h.id}>
              <span>
                {/* El detalle de una oculta responde 404 a todos menos al dueño: no se enlaza. */}
                <strong>{h.oculta ? h.nombre : <Link to={`/herramientas/${h.id}`}>{h.nombre}</Link>}</strong><br />
                <span className="text-secondary">
                  {h.categoria.nombre} · {h.propietario.nombre} {h.propietario.apellido}
                </span>
                {h.oculta && h.motivo_oculta && <><br /><span className="text-secondary">Motivo: {h.motivo_oculta}</span></>}
              </span>
              <span className="row">
                <StatusChip estado={h.estado} />
                {h.oculta && <span className="chip chip-late">Oculta</span>}
              </span>
              <div className="row">
                {enviando === h.id ? <button type="button" disabled>Guardando…</button> : h.oculta ? (
                  <button type="button" onClick={() => moderar(h, false)}>Mostrar</button>
                ) : (
                  <ReasonAction
                    id={`ocultar-${h.id}`}
                    label="Ocultar"
                    confirmLabel="Confirmar ocultar"
                    open={abierta === h.id}
                    onOpenChange={(abrir) => setAbierta(abrir ? h.id : null)}
                    onConfirm={(motivo) => moderar(h, true, motivo)}
                  />
                )}
              </div>
              {aviso?.id === h.id && (aviso.ok
                ? <p className="success" role="status">{aviso.texto}</p>
                : <ErrorMessage message={aviso.texto} />)}
            </li>
          ))}
        </ul>
      )}

      {(pagina > 1 || haySiguiente) && (
        <nav className="paginacion" aria-label="Páginas de publicaciones">
          <button type="button" onClick={() => setPagina(pagina - 1)} disabled={pagina === 1}>Anterior</button>
          <span aria-current="page">Página {pagina}</span>
          <button type="button" onClick={() => setPagina(pagina + 1)} disabled={!haySiguiente}>Siguiente</button>
        </nav>
      )}
    </>
  )
}
