// Estrellas y cantidad de calificaciones (#37). Sin calificaciones lo dice: un 0 confundiría con una mala nota.
import type { Promedio } from '../../api/types'
import { Icon } from '../icons/Icon'

export function RatingSummary({ promedio, cantidad }: Promedio) {
  if (promedio === null) return <span className="rating"><small>Sin calificaciones</small></span>
  return (
    <span className="rating">
      <Icon name="star" size={15} filled />
      <span aria-hidden="true">{promedio.toFixed(1)} <small>({cantidad})</small></span>
      <span className="sr-only">Reputación {promedio} de 5, {cantidad} {cantidad === 1 ? 'calificación' : 'calificaciones'}</span>
    </span>
  )
}
