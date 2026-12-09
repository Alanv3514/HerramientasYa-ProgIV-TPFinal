// Reputación pública de un usuario (RF-21): se llega desde el detalle de una herramienta y desde las
// solicitudes. Solo el nombre, los promedios y las reseñas: nada de contacto.
import { useParams } from 'react-router-dom'
import { getReputacion } from '../api/usuarios'
import { EmptyState } from '../components/feedback/EmptyState'
import { ErrorMessage } from '../components/feedback/ErrorMessage'
import { Loading } from '../components/feedback/Loading'
import { ReputationSummary } from '../components/reviews/ReputationSummary'
import { useFetch } from '../hooks/useFetch'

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
    <section className="pagina pagina-angosta">
      <span className="kicker">Reputación</span>
      <h1>{data.usuario.nombre} {data.usuario.apellido}</h1>
      <div className="card">
        <ReputationSummary reputacion={data} />
      </div>
    </section>
  )
}
