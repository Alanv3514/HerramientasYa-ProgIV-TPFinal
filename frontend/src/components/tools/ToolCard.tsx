// Tarjeta de una herramienta en un listado (RF-12): ilustración o foto, estado, carreras, reputación del
// propietario, precio y una acción. No sabe de dónde salen los datos: la pantalla del catálogo (#29) arma
// el objeto a partir de GET /herramientas y le pasa la acción (Solicitar, Editar…).
// En «Mis herramientas» (#31) no hay propietario (es quien mira) y las acciones llegan como children.
import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'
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
  foto?: string | null // dirección completa de la primera foto (#43); sin foto, la ilustración
  // Sin propietario no se muestran la reputación ni «Publicado por» (en «Mis herramientas» es quien mira).
  // Con id, el nombre lleva a su perfil público, con su reputación y sus publicaciones (#144).
  propietario?: { id?: number; nombre: string; reputacion: number | null; calificaciones: number }
}

interface Props {
  herramienta: ToolCardData
  // La acción junto al precio. Sin ella, la tarjeta no lleva botón ahí.
  actionLabel?: string
  onAction?: () => void
  drawing?: ToolDrawing // ilustración de reemplazo cuando no hay foto
  tone?: ToolTone
  children?: ReactNode // contenido extra al pie: avisos y acciones de quien publica
}

export function ToolCard({
  herramienta: h, actionLabel, onAction, drawing = 'multimeter', tone = 'blue', children,
}: Props) {
  const disponible = h.estado === 'ACTIVA'
  const propietario = h.propietario

  return (
    <article className="tool-card">
      <div className="card-media">
        {h.foto ? <img className="foto" src={h.foto} alt={`Foto de ${h.nombre}`} loading="lazy" /> : <ToolArt drawing={drawing} tone={tone} />}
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
          {propietario && (propietario.reputacion === null ? (
            <span className="rating"><small>Sin calificaciones</small></span>
          ) : (
            <span
              className="rating"
              aria-label={`Reputación ${propietario.reputacion} de 5, ${propietario.calificaciones} calificaciones`}
            >
              <Icon name="star" size={15} filled />{propietario.reputacion.toFixed(1)}{' '}
              <small>({propietario.calificaciones})</small>
            </span>
          ))}
        </div>
        {propietario && (
          <div className="owner-row">
            <span className="owner-avatar" aria-hidden="true">{propietario.nombre.slice(0, 1)}</span>
            <span>Publicado por {propietario.id === undefined
              ? <b>{propietario.nombre}</b>
              : <Link to={`/usuarios/${propietario.id}`}><b>{propietario.nombre}</b></Link>}</span>
            <span className="verified" title="Usuario validado"><Icon name="check" size={12} /></span>
          </div>
        )}
        <div className="price-row">
          <div>
            <strong>{formatearMonto(h.precio_dia)}</strong><span>/ día</span>
            <small>Depósito {formatearMonto(h.deposito)}</small>
          </div>
          {/* Naranja solo si está disponible: es la acción principal de la tarjeta. */}
          {actionLabel && onAction && (
            <button type="button" className={disponible ? 'btn-cta' : undefined} onClick={onAction}>
              {actionLabel}
            </button>
          )}
        </div>
        {children && <div className="card-extra">{children}</div>}
      </div>
    </article>
  )
}
