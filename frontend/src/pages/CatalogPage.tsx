// Catálogo público (RF-12) con filtros (RF-13) y paginación (RNF-07).
// Los filtros y la página viven en la URL (?q=&categoria=&pagina=…): al volver del detalle se mantienen,
// y el buscador del inicio llega acá con ?q=.
import { type ChangeEvent, type SubmitEvent, useState } from 'react'
import { useLocation, useNavigate, useSearchParams } from 'react-router-dom'
import { getCarreras } from '../api/carreras'
import { urlDeApi } from '../api/client'
import { getCategorias } from '../api/categorias'
import { getCatalogo } from '../api/herramientas'
import type { Carrera, Categoria, CatalogoFiltros, HerramientaCatalogo } from '../api/types'
import { EmptyState } from '../components/feedback/EmptyState'
import { ErrorMessage } from '../components/feedback/ErrorMessage'
import { Loading } from '../components/feedback/Loading'
import { toolArtFor } from '../components/tools/toolArtFor'
import { ToolCard, type ToolCardData } from '../components/tools/ToolCard'
import { useFetch } from '../hooks/useFetch'

const POR_PAGINA = 20 // RNF-07
const FILTROS: (keyof CatalogoFiltros)[] = ['q', 'categoria', 'carrera', 'min', 'max', 'desde', 'hasta']

// Lee los filtros de la URL. Lo que no está queda como texto vacío (= sin filtro).
function leerFiltros(params: URLSearchParams): CatalogoFiltros {
  return Object.fromEntries(FILTROS.map((clave) => [clave, params.get(clave) ?? '']))
}

// La API no trae foto, estado ni reputación en el catálogo: solo lista herramientas ACTIVA (RN-02),
// y la reputación llega con la #37.
function aTarjeta(h: HerramientaCatalogo): ToolCardData {
  return {
    nombre: h.nombre,
    descripcion: h.descripcion,
    categoria: h.categoria.nombre,
    carreras: h.carreras.map((c) => c.nombre),
    conservacion: h.conservacion,
    precio_dia: h.precio_dia,
    deposito: h.deposito,
    estado: 'ACTIVA',
    foto: h.fotos[0] ? urlDeApi(h.fotos[0].url) : null, // RF-12: la primera foto
    propietario: { nombre: `${h.propietario.nombre} ${h.propietario.apellido}`, reputacion: h.reputacion_propietario.promedio,
      calificaciones: h.reputacion_propietario.cantidad },
  }
}

export function CatalogPage() {
  const navigate = useNavigate()
  const location = useLocation()
  const [searchParams, setSearchParams] = useSearchParams()
  const filtros = leerFiltros(searchParams)
  const pagina = Math.max(1, Number(searchParams.get('pagina')) || 1)

  // La API manda el total con estos filtros (#84): alcanza para «N resultados» y para saber cuántas páginas hay.
  const { data, error, loading } = useFetch(
    () => getCatalogo(filtros, (pagina - 1) * POR_PAGINA, POR_PAGINA),
    [searchParams.toString()],
  )
  const categorias = useFetch(getCategorias, [])
  const carreras = useFetch(getCarreras, [])

  const herramientas = data?.items ?? []
  const total = data?.total ?? 0
  const paginas = Math.max(1, Math.ceil(total / POR_PAGINA))
  const hayFiltros = FILTROS.some((clave) => filtros[clave])

  // Al filtrar se vuelve a la página 1. Solo quedan en la URL los filtros con valor.
  function buscar(nuevos: CatalogoFiltros) {
    const params = new URLSearchParams()
    for (const clave of FILTROS) {
      const valor = nuevos[clave]?.trim()
      if (valor) params.set(clave, valor)
    }
    setSearchParams(params)
  }

  function irAPagina(nueva: number) {
    const params = new URLSearchParams(searchParams)
    if (nueva > 1) params.set('pagina', String(nueva))
    else params.delete('pagina')
    setSearchParams(params)
    window.scrollTo({ top: 0 })
  }

  return (
    <section className="pagina">
      <span className="kicker">Catálogo</span>
      <h1>Herramientas para tu práctica</h1>
      <p className="text-secondary">Filtrá por carrera, categoría, precio o las fechas en que la necesitás.</p>

      {/* key: si la URL cambia desde afuera (atrás, el buscador del inicio), el formulario se rearma con ella. */}
      <CatalogFilters
        key={searchParams.toString()}
        inicial={filtros}
        categorias={categorias.data ?? []}
        carreras={carreras.data ?? []}
        onBuscar={buscar}
        onLimpiar={() => setSearchParams({})}
      />
      <ErrorMessage message={categorias.error ?? carreras.error} />

      {loading && <Loading text="Buscando herramientas…" />}
      <ErrorMessage message={error} />
      {!loading && !error && herramientas.length === 0 && (
        <EmptyState
          title={pagina > 1 ? 'No hay más resultados' : 'No encontramos herramientas'}
          action={hayFiltros ? (
            <button type="button" onClick={() => setSearchParams({})}>Limpiar filtros</button>
          ) : undefined}
        >
          {hayFiltros ? 'Probá con otros filtros o con otras fechas.' : 'Todavía no hay herramientas publicadas.'}
        </EmptyState>
      )}

      {!loading && !error && total > 0 && (
        <p className="resultados" role="status">
          {total === 1 ? '1 herramienta' : `${total} herramientas`}{hayFiltros ? ' con estos filtros' : ''}
        </p>
      )}

      {!loading && herramientas.length > 0 && (
        <div className="tool-grid">
          {herramientas.map((h) => (
            <ToolCard
              key={h.id}
              herramienta={aTarjeta(h)}
              actionLabel="Ver detalle"
              // El detalle recibe esta URL, con filtros y página, para que «Volver» la restaure (#30).
              onAction={() => navigate(`/herramientas/${h.id}`, { state: { volverA: location.pathname + location.search } })}
              // Sin fotos, la ilustración varía para que la grilla no se vea repetida.
              {...toolArtFor(h.id)}
            />
          ))}
        </div>
      )}

      {!loading && (pagina > 1 || paginas > 1) && (
        <nav className="paginacion" aria-label="Páginas del catálogo">
          <button type="button" onClick={() => irAPagina(pagina - 1)} disabled={pagina === 1}>Anterior</button>
          <span aria-current="page">Página {pagina} de {paginas}</span>
          <button type="button" onClick={() => irAPagina(pagina + 1)} disabled={pagina >= paginas}>Siguiente</button>
        </nav>
      )}
    </section>
  )
}

interface FiltersProps {
  inicial: CatalogoFiltros
  categorias: Categoria[]
  carreras: Carrera[]
  onBuscar: (filtros: CatalogoFiltros) => void
  onLimpiar: () => void
}

// Formulario de filtros (RF-13). Guarda lo que se escribe y recién lo pasa a la URL al tocar «Buscar».
function CatalogFilters({ inicial, categorias, carreras, onBuscar, onLimpiar }: FiltersProps) {
  const [f, setF] = useState(inicial)
  const cambiar = (clave: keyof CatalogoFiltros) =>
    (event: ChangeEvent<HTMLInputElement | HTMLSelectElement>) => setF({ ...f, [clave]: event.target.value })

  function handleSubmit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    onBuscar(f)
  }

  return (
    <form className="card filtros" role="search" aria-label="Filtros del catálogo" onSubmit={handleSubmit}>
      <div className="field filtro-texto">
        <label htmlFor="filtro-q">Buscar</label>
        <input id="filtro-q" type="search" value={f.q} onChange={cambiar('q')}
          placeholder="Nombre, descripción o materia" />
      </div>
      <div className="form-grid">
        <div className="field">
          <label htmlFor="filtro-categoria">Categoría</label>
          <select id="filtro-categoria" value={f.categoria} onChange={cambiar('categoria')}>
            <option value="">Todas las categorías</option>
            {categorias.map((c) => <option key={c.id} value={c.id}>{c.nombre}</option>)}
          </select>
        </div>
        <div className="field">
          <label htmlFor="filtro-carrera">Carrera</label>
          <select id="filtro-carrera" value={f.carrera} onChange={cambiar('carrera')}>
            <option value="">Todas las carreras</option>
            {carreras.map((c) => <option key={c.id} value={c.id}>{c.nombre}</option>)}
          </select>
        </div>
        <div className="field">
          <label htmlFor="filtro-min">Precio por día desde</label>
          <input id="filtro-min" type="number" min="0" step="0.01" value={f.min} onChange={cambiar('min')}
            placeholder="Ej.: 1000" />
        </div>
        <div className="field">
          <label htmlFor="filtro-max">Precio por día hasta</label>
          <input id="filtro-max" type="number" min={f.min || '0'} step="0.01" value={f.max} onChange={cambiar('max')}
            placeholder="Ej.: 5000" />
        </div>
        {/* Disponibilidad (RF-13): las dos fechas van juntas, por eso una vuelve obligatoria a la otra. */}
        <div className="field">
          <label htmlFor="filtro-desde">Disponible desde</label>
          <input id="filtro-desde" type="date" value={f.desde} onChange={cambiar('desde')}
            max={f.hasta || undefined} required={Boolean(f.hasta)} placeholder="dd/mm/aaaa" />
        </div>
        <div className="field">
          <label htmlFor="filtro-hasta">Disponible hasta</label>
          <input id="filtro-hasta" type="date" value={f.hasta} onChange={cambiar('hasta')}
            min={f.desde || undefined} required={Boolean(f.desde)} placeholder="dd/mm/aaaa" />
        </div>
      </div>
      <div className="row">
        <button type="submit" className="btn-primary">Buscar</button>
        <button type="button" onClick={onLimpiar}>Limpiar filtros</button>
      </div>
    </form>
  )
}
