// Perfil público de un usuario: su reputación (RF-21) y sus publicaciones (#144). Se llega desde «Publicado por»
// en el catálogo y en el detalle, y desde las solicitudes. Solo el nombre, los promedios, las reseñas y lo que
// cualquiera ve en el catálogo: nada de contacto.
import { useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { getCatalogo } from '../api/herramientas'
import { getReputacion } from '../api/usuarios'
import { EmptyState } from '../components/feedback/EmptyState'
import { ErrorMessage } from '../components/feedback/ErrorMessage'
import { Loading } from '../components/feedback/Loading'
import { ReputationSummary } from '../components/reviews/ReputationSummary'
import { catalogoATarjeta } from '../components/tools/catalogCard'
import { toolArtFor } from '../components/tools/toolArtFor'
import { ToolCard } from '../components/tools/ToolCard'
import { useFetch } from '../hooks/useFetch'

const POR_PAGINA = 8 // dos filas de la grilla

export function UserReputationPage() {
  const { id } = useParams()
  const { data, error, loading } = useFetch(() => getReputacion(Number(id)), [id])

  if (loading && !data) return <section className="pagina pagina-angosta"><Loading /></section>
  if (error) {
    return (
      <section className="pagina pagina-angosta">
        {/* useFetch da solo el mensaje: el 404 de la API dice «Usuario no encontrado». */}
        {error === 'Usuario no encontrado'
          ? <EmptyState title="No encontramos a ese usuario" icon="user" headingLevel="h1" />
          : <ErrorMessage message={error} />}
      </section>
    )
  }
  if (!data) return null

  return (
    <section className="pagina">
      <div className="pagina-angosta">
        <span className="kicker">Reputación</span>
        <h1>{data.usuario.nombre} {data.usuario.apellido}</h1>
        <div className="card">
          <ReputationSummary reputacion={data} />
        </div>
      </div>
      {/* key: al pasar al perfil de otra persona, la página de publicaciones vuelve a la primera. */}
      <OwnerTools key={id} usuarioId={Number(id)} />
    </section>
  )
}

// #144: lo que publica, con las mismas reglas del catálogo (solo ACTIVA, no ocultas, de usuarios validados).
function OwnerTools({ usuarioId }: { usuarioId: number }) {
  const navigate = useNavigate()
  const [pagina, setPagina] = useState(1)
  const { data, error, loading } = useFetch(
    () => getCatalogo({ propietario: String(usuarioId) }, (pagina - 1) * POR_PAGINA, POR_PAGINA),
    [usuarioId, pagina],
  )
  const herramientas = data?.items ?? []
  const paginas = Math.max(1, Math.ceil((data?.total ?? 0) / POR_PAGINA))

  return (
    <section className="publicaciones-perfil" aria-labelledby="publicaciones-titulo">
      <h2 id="publicaciones-titulo">Sus publicaciones</h2>
      {loading && <Loading text="Cargando publicaciones…" />}
      <ErrorMessage message={error} />
      {!loading && !error && herramientas.length === 0 && (
        <EmptyState title="No tiene herramientas publicadas" icon="tool" headingLevel="h3">
          Cuando publique alguna, la vas a ver acá y en el catálogo.
        </EmptyState>
      )}
      {!loading && herramientas.length > 0 && (
        <div className="tool-grid">
          {herramientas.map((h) => (
            <ToolCard
              key={h.id}
              herramienta={catalogoATarjeta(h, false)}
              actionLabel="Ver detalle"
              onAction={() => navigate(`/herramientas/${h.id}`)}
              {...toolArtFor(h.id)}
            />
          ))}
        </div>
      )}
      {!loading && paginas > 1 && (
        <nav className="paginacion" aria-label="Páginas de sus publicaciones">
          <button type="button" onClick={() => setPagina(pagina - 1)} disabled={pagina === 1}>Anterior</button>
          <span aria-current="page">Página {pagina} de {paginas}</span>
          <button type="button" onClick={() => setPagina(pagina + 1)} disabled={pagina >= paginas}>Siguiente</button>
        </nav>
      )}
    </section>
  )
}
