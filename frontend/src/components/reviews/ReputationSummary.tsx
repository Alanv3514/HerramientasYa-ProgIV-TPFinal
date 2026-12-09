// La reputación de un usuario en sus dos roles, con las últimas reseñas (RF-21).
// La usan Mi perfil y la página pública: cada una pide los datos y se los pasa.
import type { Reputacion } from '../../api/types'
import { RatingSummary } from './RatingSummary'
import { ReviewList } from './ReviewList'

export function ReputationSummary({ reputacion }: { reputacion: Reputacion }) {
  return (
    <>
      <dl className="summary">
        <div><dt>Como propietario</dt><dd><RatingSummary {...reputacion.como_propietario} /></dd></div>
        <div><dt>Como cliente</dt><dd><RatingSummary {...reputacion.como_cliente} /></dd></div>
      </dl>
      <h3>Últimas reseñas</h3>
      {reputacion.resenas.length > 0
        ? <ReviewList resenas={reputacion.resenas} mostrarRol />
        : <p className="text-secondary">Todavía no tiene reseñas.</p>}
    </>
  )
}
