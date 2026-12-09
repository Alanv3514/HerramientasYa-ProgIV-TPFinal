// Ventana para pedir una herramienta (RF-15): fechas, costo estimado y confirmación.
// No sabe de la API: la pantalla que la abre le pasa onSubmit, que llama a POST /alquileres.
// El costo de acá es una vista previa; el definitivo lo calcula y guarda el backend (RN-05).
import { type SubmitEvent, useState } from 'react'
import type { RangoOcupado } from '../../api/types'
import { formatearFecha, formatearMonto } from '../../utils/formato'
import { ErrorMessage } from '../feedback/ErrorMessage'
import { Icon } from '../icons/Icon'
import { Modal } from '../ui/Modal'

interface Props {
  herramienta: { nombre: string; precio_dia: string; deposito: string; propietario: string }
  ocupados?: RangoOcupado[] // de la más próxima a la más lejana, como los manda la API
  onSubmit: (fechaInicio: string, fechaFin: string) => Promise<void>
  onClose: () => void
}

const MAX_DIAS = 30 // RN-03

// Hoy como "aaaa-mm-dd" en la hora local (toISOString daría la fecha UTC, que de noche ya es mañana).
function hoy(): string {
  const d = new Date()
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

// Días entre dos fechas "aaaa-mm-dd", contando los dos extremos (RN-05: fin − inicio + 1).
// Se calcula en UTC para que un cambio de horario no corra un día.
function diasEntre(inicio: string, fin: string): number {
  const ms = Date.parse(`${fin}T00:00:00Z`) - Date.parse(`${inicio}T00:00:00Z`)
  return Math.round(ms / 86_400_000) + 1
}

function sumarDias(fecha: string, dias: number): string {
  return new Date(Date.parse(`${fecha}T00:00:00Z`) + dias * 86_400_000).toISOString().slice(0, 10)
}

// La ventana abre en el primer día libre, así no arranca mostrando un error.
// Las fechas "aaaa-mm-dd" se comparan como texto: el orden alfabético es el cronológico.
function primerDiaLibre(ocupados: RangoOcupado[]): string {
  let dia = hoy()
  for (const o of ocupados) {
    if (o.fecha_inicio <= dia && dia <= o.fecha_fin) dia = sumarDias(o.fecha_fin, 1)
  }
  return dia
}

// Qué impide pedir esas fechas, o null. Son las mismas reglas del backend, que es el que decide (RN-03, RN-04).
function problemaCon(inicio: string, fin: string, ocupados: RangoOcupado[]): string | null {
  if (!inicio || !fin) return 'Elegí las dos fechas.'
  if (fin < inicio) return 'La fecha de fin no puede ser anterior al inicio.'
  if (diasEntre(inicio, fin) > MAX_DIAS) return `El alquiler puede durar hasta ${MAX_DIAS} días.`
  const choque = ocupados.find((o) => o.fecha_inicio <= fin && inicio <= o.fecha_fin)
  if (choque) return `Está reservada del ${formatearFecha(choque.fecha_inicio)} al ${formatearFecha(choque.fecha_fin)}.`
  return null
}

export function RentalRequestModal({ herramienta, ocupados = [], onSubmit, onClose }: Props) {
  const [fechaInicio, setFechaInicio] = useState(() => primerDiaLibre(ocupados))
  const [fechaFin, setFechaFin] = useState(fechaInicio)
  const [enviando, setEnviando] = useState(false)
  const [enviada, setEnviada] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const problema = problemaCon(fechaInicio, fechaFin, ocupados)
  const dias = fechaInicio && fechaFin ? diasEntre(fechaInicio, fechaFin) : 0
  const costo = dias * Number(herramienta.precio_dia)
  const valido = dias >= 1 && dias <= MAX_DIAS // hay un costo para mostrar

  async function handleSubmit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    setError(null)
    setEnviando(true)
    try {
      await onSubmit(fechaInicio, fechaFin)
      setEnviada(true)
    } catch (e) {
      setError((e as Error).message) // por ejemplo, 409 si las fechas se superponen (RN-04)
    } finally {
      setEnviando(false)
    }
  }

  // Una sola Modal: al pasar a la confirmación cambia el contenido, no la ventana (el foco no salta).
  return (
    <Modal titleId="solicitud-titulo" onClose={onClose}>
      {enviada ? (
        <div className="confirmation">
          <span className="confirmation-icon"><Icon name="check" size={34} /></span>
          <span className="kicker">Solicitud enviada</span>
          <h2 id="solicitud-titulo">¡Listo, ya pediste la herramienta!</h2>
          <p>
            {herramienta.propietario} recibió tu solicitud. Cuando la confirme, van a poder acordar el pago y
            la entrega.
          </p>
          <button type="button" className="btn-cta btn-block" onClick={onClose}>Entendido</button>
        </div>
      ) : (
        <form onSubmit={handleSubmit}>
          <span className="kicker">Nueva solicitud</span>
          <h2 id="solicitud-titulo">{herramienta.nombre}</h2>
          <p className="modal-subtitle">Elegí las fechas de tu práctica.</p>

          <div className="date-fields">
            <div className="field">
              <label htmlFor="solicitud-inicio">Desde</label>
              <input id="solicitud-inicio" type="date" value={fechaInicio} min={hoy()} required autoFocus
                onChange={(event) => setFechaInicio(event.target.value)} />
            </div>
            <span><Icon name="arrow" size={18} /></span>
            <div className="field">
              <label htmlFor="solicitud-fin">Hasta</label>
              <input id="solicitud-fin" type="date" value={fechaFin} min={fechaInicio} required
                max={fechaInicio ? sumarDias(fechaInicio, MAX_DIAS - 1) : undefined} aria-invalid={problema !== null} aria-describedby="solicitud-fin-error"
                onChange={(event) => setFechaFin(event.target.value)} />
            </div>
          </div>
          {/* #88: la línea del aviso está siempre, vacía si no hay problema: al aparecer no mueve los campos. */}
          <p id="solicitud-fin-error" className="field-error date-error" aria-live="polite">{problema}</p>

          {/* El resumen conserva su lugar: con fechas inválidas dice qué falta en vez de desaparecer. */}
          <dl className="summary">
            <div>
              <dt>{valido ? `${dias} ${dias === 1 ? 'día' : 'días'} × ${formatearMonto(herramienta.precio_dia)}` : 'Elegí fechas válidas para ver el costo'}</dt>
              <dd>{valido ? formatearMonto(costo) : '—'}</dd>
            </div>
            <div><dt>Depósito en garantía</dt><dd>{formatearMonto(herramienta.deposito)}</dd></div>
            <div className="total">
              <dt>Total a acordar</dt>
              <dd>{valido ? formatearMonto(costo + Number(herramienta.deposito)) : '—'}</dd>
            </div>
          </dl>

          <p className="modal-notice">
            <Icon name="shield" size={18} />
            La plataforma no cobra nada: el pago y la entrega se acuerdan entre ustedes.
          </p>
          <ErrorMessage message={error} />
          <button type="submit" className="btn-cta btn-block" disabled={problema !== null || enviando}>
            {enviando ? 'Enviando…' : 'Solicitar alquiler'} <Icon name="arrow" size={18} />
          </button>
        </form>
      )}
    </Modal>
  )
}
