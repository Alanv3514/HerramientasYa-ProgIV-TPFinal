// Chip con el estado de un usuario, una herramienta o un alquiler (requisitos §4 y §6).
// El color sale de un solo lugar, así el mismo estado se ve igual en todas las pantallas.
type Tone = 'available' | 'pending' | 'late' | 'inuse'

const ESTADOS: Record<string, { texto: string; tone: Tone }> = {
  // Usuario
  PENDIENTE: { texto: 'Pendiente de validación', tone: 'pending' },
  VALIDADO: { texto: 'Validado', tone: 'available' },
  SUSPENDIDO: { texto: 'Suspendido', tone: 'late' },
  // Herramienta
  ACTIVA: { texto: 'Disponible', tone: 'available' },
  INACTIVA: { texto: 'Inactiva', tone: 'inuse' },
  FUERA_DE_SERVICIO: { texto: 'Fuera de servicio', tone: 'inuse' },
  // Alquiler (RF-16)
  SOLICITADO: { texto: 'Solicitado', tone: 'pending' },
  CONFIRMADO: { texto: 'Pendiente de entrega', tone: 'pending' },
  EN_CURSO: { texto: 'En uso', tone: 'inuse' },
  FINALIZADO: { texto: 'Finalizado', tone: 'available' },
  RECHAZADO: { texto: 'Rechazado', tone: 'late' },
  CANCELADO: { texto: 'Cancelado', tone: 'inuse' },
}

interface Props {
  estado: string
  label?: string // para precisar el texto sin cambiar el color, por ejemplo «En uso hasta 18/12/2026»
}

export function StatusChip({ estado, label }: Props) {
  // Un estado que no está en la tabla se muestra igual, en gris.
  const definido = ESTADOS[estado] ?? { texto: estado, tone: 'inuse' }
  return <span className={`chip chip-${definido.tone}`}>{label ?? definido.texto}</span>
}
