// Reseñas de un usuario (RF-21): puntaje, comentario, quién la escribió y cuándo.
import type { Resena } from '../../api/types'
import { formatearMomento } from '../../utils/formato'
import { RatingSummary } from './RatingSummary'

export function ReviewList({ resenas }: { resenas: Resena[] }) {
  return (
    <ul className="lista">
      {resenas.map((r, i) => (
        // Las reseñas no traen id: la fecha con el índice alcanza, la lista no se reordena.
        <li key={`${r.fecha}-${i}`}>
          <span>
            <RatingSummary promedio={r.puntaje} cantidad={1} />{' '}
            <span className="text-secondary">{r.autor} · {formatearMomento(r.fecha)}</span>
            {r.comentario && <><br />{r.comentario}</>}
          </span>
        </li>
      ))}
    </ul>
  )
}
