// Calificar a la otra parte al terminar un alquiler (RF-20): de 1 a 5 estrellas y un comentario opcional.
// No sabe de la API: la pantalla que lo abre le pasa onSubmit.
import { type SubmitEvent, useState } from 'react'
import { ErrorMessage } from '../feedback/ErrorMessage'
import { Icon } from '../icons/Icon'
import { Modal } from '../ui/Modal'

interface Props {
  nombre: string // a quién se califica
  onSubmit: (puntaje: number, comentario: string) => Promise<void>
  onClose: () => void
}

export function RatingModal({ nombre, onSubmit, onClose }: Props) {
  const [puntaje, setPuntaje] = useState(0) // 0 = todavía no eligió
  const [comentario, setComentario] = useState('')
  const [enviando, setEnviando] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function handleSubmit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    setError(null)
    setEnviando(true)
    try {
      await onSubmit(puntaje, comentario)
    } catch (e) {
      setError((e as Error).message) // por ejemplo, 409 «Ya calificaste este alquiler»
      setEnviando(false)
    }
  }

  return (
    <Modal titleId="calificar-titulo" onClose={onClose}>
      <form onSubmit={handleSubmit}>
        <span className="kicker">Alquiler finalizado</span>
        <h2 id="calificar-titulo">¿Cómo te fue con {nombre}?</h2>
        <p className="modal-subtitle">Tu opinión ayuda a quienes alquilen después.</p>

        {/* Son radios con forma de estrella: se eligen también con las flechas del teclado. */}
        <fieldset>
          <legend>Puntaje</legend>
          <div className="estrellas rating">
            {[1, 2, 3, 4, 5].map((n) => (
              <label key={n}>
                <input type="radio" name="puntaje" className="sr-only" value={n} checked={puntaje === n} required
                  onChange={() => setPuntaje(n)} />
                <Icon name="star" size={32} filled={n <= puntaje} />
                <span className="sr-only">{n} {n === 1 ? 'estrella' : 'estrellas'}</span>
              </label>
            ))}
          </div>
        </fieldset>

        <div className="field">
          <label htmlFor="calificar-comentario">Comentario (opcional)</label>
          <textarea id="calificar-comentario" value={comentario} maxLength={500} rows={3}
            onChange={(event) => setComentario(event.target.value)}
            placeholder="Ej.: Entregó en fecha y la herramienta estaba impecable" />
          <span className="field-help">La calificación es pública y no se puede cambiar.</span>
        </div>

        <ErrorMessage message={error} />
        <button type="submit" className="btn-primary btn-block" disabled={puntaje === 0 || enviando}>
          {enviando ? 'Enviando…' : 'Calificar'}
        </button>
      </form>
    </Modal>
  )
}
