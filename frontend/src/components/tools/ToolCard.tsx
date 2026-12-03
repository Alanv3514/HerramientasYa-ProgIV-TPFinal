// Tarjeta de una herramienta en un listado (RF-12): ilustración o foto, estado, carreras, reputación del
// propietario, precio y una acción. No sabe de dónde salen los datos: la pantalla del catálogo (#29) arma
// el objeto a partir de GET /herramientas y le pasa la acción (Solicitar, Editar…).
import { formatearConservacion, formatearFecha, formatearMonto } from '../../utils/formato'
import { Icon } from '../icons/Icon'
import { StatusChip } from '../ui/StatusChip'
import { ToolArt, type ToolDrawing, type ToolTone } from './ToolArt'

// Lo que la tarjeta necesita mostrar. Los nombres siguen el modelo de datos (requisitos §6).
export interface ToolCardData {
  nombre: string
  descripcion: string
  categoria: string
  carreras: string[]
  conservacion?: string // NUEVA, MUY_BUENA…; opcional mientras no todas las pantallas la tengan
  precio_dia: string // Decimal del backend, llega como texto
  deposito: string
  estado: string
  ocupada_hasta?: string | null // fin del alquiler en curso, si hay
  propietario: { nombre: string; reputacion: number | null; calificaciones: number }
}

interface Props {
  herramienta: ToolCardData
  actionLabel: string
  onAction: () => void
  drawing?: ToolDrawing // ilustración mientras no haya foto
  tone?: ToolTone
}

export function ToolCard({ herramienta: h, actionLabel, onAction, drawing = 'multimeter', tone = 'blue' }: Props) {
  const disponible = h.estado === 'ACTIVA'
  const { reputacion, calificaciones } = h.propietario

  return (
    <article className="tool-card">
      <div className="card-media">
        <ToolArt drawing={drawing} tone={tone} />
        <StatusChip
          estado={h.estado}
          label={h.ocupada_hasta ? `En uso hasta ${formatearFecha(h.ocupada_hasta)}` : undefined}
        />
      </div>
      <div className="card-content">
        <span className="tool-category">{h.categoria}</span>
        <h3>{h.nombre}</h3>
        <p className="tool-model">{h.descripcion}</p>
        {h.conservacion && <p className="tool-conservation">Conservación: <b>{formatearConservacion(h.conservacion)}</b></p>}
        <div className="tool-meta">
          <span><Icon name="cap" size={15} />{h.carreras.join(', ')}</span>
          {reputacion === null ? (
            <span className="rating"><small>Sin calificaciones</small></span>
          ) : (
            <span className="rating" aria-label={`Reputación ${reputacion} de 5, ${calificaciones} calificaciones`}>
              <Icon name="star" size={15} filled />{reputacion.toFixed(1)} <small>({calificaciones})</small>
            </span>
          )}
        </div>
        <div className="owner-row">
          <span className="owner-avatar" aria-hidden="true">{h.propietario.nombre.slice(0, 1)}</span>
          <span>Publicado por <b>{h.propietario.nombre}</b></span>
          <span className="verified" title="Usuario validado"><Icon name="check" size={12} /></span>
        </div>
        <div className="price-row">
          <div>
            <strong>{formatearMonto(h.precio_dia)}</strong><span>/ día</span>
            <small>Depósito {formatearMonto(h.deposito)}</small>
          </div>
          {/* Naranja solo si está disponible: es la acción principal de la tarjeta. */}
          <button type="button" className={disponible ? 'btn-cta' : undefined} onClick={onAction}>
            {actionLabel}
          </button>
        </div>
      </div>
    </article>
  )
}
