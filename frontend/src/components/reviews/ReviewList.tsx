// Reseñas de un usuario (RF-21): puntaje, comentario, quién la escribió y cuándo.
import type { Resena } from '../../api/types'
import { formatearMomento } from '../../utils/formato'
import { RatingSummary } from './RatingSummary'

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
            <RatingSummary promedio={r.puntaje} cantidad={1} />{' '}
            <span className="text-secondary">{r.autor} · {formatearMomento(r.fecha)}
              {mostrarRol && ` · como ${r.rol_calificado === 'PROPIETARIO' ? 'propietario' : 'cliente'}`}</span>
            {r.comentario && <><br />{r.comentario}</>}
          </span>
        </li>
      ))}
    </ul>
  )
}
