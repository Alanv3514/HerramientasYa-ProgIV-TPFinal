// Ventana para pedir una herramienta (RF-15): fechas, costo estimado y confirmación.
// No sabe de la API: la pantalla que la abre (#32) le pasa onSubmit, que llama a POST /alquileres.
// El costo de acá es una vista previa; el definitivo lo calcula y guarda el backend (RN-05).
import { type SubmitEvent, useState } from 'react'
import { formatearMonto } from '../../utils/formato'
import { ErrorMessage } from '../feedback/ErrorMessage'
import { Icon } from '../icons/Icon'
import { Modal } from '../ui/Modal'

interface Props {
  herramienta: { nombre: string; precio_dia: string; deposito: string; propietario: string }
  onSubmit: (fechaInicio: string, fechaFin: string) => Promise<void>
  onClose: () => void
}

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

export function RentalRequestModal({ herramienta, onSubmit, onClose }: Props) {
  const [fechaInicio, setFechaInicio] = useState(hoy())
  const [fechaFin, setFechaFin] = useState(hoy())
  const [enviando, setEnviando] = useState(false)
  const [enviada, setEnviada] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const dias = fechaInicio && fechaFin ? diasEntre(fechaInicio, fechaFin) : 0
  const fechasValidas = dias >= 1
  const costo = dias * Number(herramienta.precio_dia)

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
                aria-invalid={!fechasValidas} aria-describedby="solicitud-fin-error"
                onChange={(event) => setFechaFin(event.target.value)} />
              {!fechasValidas && (
                <span id="solicitud-fin-error" className="field-error">La fecha de fin no puede ser anterior al inicio.</span>
              )}
            </div>
          </div>

          {fechasValidas && (
            <dl className="summary">
              <div><dt>{dias} {dias === 1 ? 'día' : 'días'} × {formatearMonto(herramienta.precio_dia)}</dt><dd>{formatearMonto(costo)}</dd></div>
              <div><dt>Depósito en garantía</dt><dd>{formatearMonto(herramienta.deposito)}</dd></div>
              <div className="total"><dt>Total a acordar</dt><dd>{formatearMonto(costo + Number(herramienta.deposito))}</dd></div>
            </dl>
          )}

          <p className="modal-notice">
            <Icon name="shield" size={18} />
            La plataforma no cobra nada: el pago y la entrega se acuerdan entre ustedes.
          </p>
          <ErrorMessage message={error} />
          <button type="submit" className="btn-cta btn-block" disabled={!fechasValidas || enviando}>
            {enviando ? 'Enviando…' : 'Solicitar alquiler'} <Icon name="arrow" size={18} />
          </button>
        </form>
      )}
    </Modal>
  )
}
