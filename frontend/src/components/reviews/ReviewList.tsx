// Reseñas de un usuario (RF-21): puntaje, comentario, quién la escribió y cuándo.
import type { Resena } from '../../api/types'
import { formatearMomento } from '../../utils/formato'
import { Icon } from '../icons/Icon'

interface Props {
  resenas: Resena[]
  mostrarRol?: boolean // en el perfil se mezclan las de los dos roles
}

export function ReviewList({ resenas, mostrarRol = false }: Props) {
  return (
    <ul className="lista">
      {resenas.map((r, i) => (
        // Las reseñas no traen id: la fecha con el índice alcanza, la lista no se reordena.
        <li key={`${r.fecha}-${i}`}>
          <span>
            {/* El puntaje de una reseña, sin cantidad: «5.0 (1)» no tendría sentido acá. */}
            <span className="rating">
              <Icon name="star" size={15} filled />
              <span aria-hidden="true">{r.puntaje}</span>
              <span className="sr-only">Puntaje {r.puntaje} de 5</span>
            </span>{' '}
            <span className="text-secondary">{r.autor} · {formatearMomento(r.fecha)}
              {mostrarRol && ` · como ${r.rol_calificado === 'PROPIETARIO' ? 'propietario' : 'cliente'}`}</span>
            {r.comentario && <><br />{r.comentario}</>}
          </span>
        </li>
      ))}
    </ul>
  )
}
