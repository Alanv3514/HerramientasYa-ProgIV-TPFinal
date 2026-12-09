// Mi constancia (#130): verla, y mientras la cuenta espera la validación, subir otra.
// Si el ADMIN pidió otra, muestra su motivo.
import { type FormEvent, useState } from 'react'
import { getMiConstancia, subirConstancia } from '../../api/constancias'
import type { Me } from '../../api/types'
import { useAuth } from '../../context/useAuth'
import { formatearMomento } from '../../utils/formato'
import { ErrorMessage } from '../feedback/ErrorMessage'
import { Icon } from '../icons/Icon'
import { DocumentModal } from '../ui/DocumentModal'
import { CertificateInput } from './CertificateInput'

export function CertificateCard({ user }: { user: Me }) {
  const { refreshSession } = useAuth()
  const [viendo, setViendo] = useState(false)
  const [archivo, setArchivo] = useState<File | null>(null)
  const [enviando, setEnviando] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [mensaje, setMensaje] = useState<string | null>(null)
  const { constancia } = user
  const pendiente = user.estado === 'PENDIENTE' // la API solo la deja cambiar mientras espera la validación

  async function subir(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget // después del await, React ya no lo tiene
    if (!archivo) return
    setError(null)
    setMensaje(null)
    setEnviando(true)
    try {
      await subirConstancia(archivo)
      await refreshSession() // trae la fecha nueva y borra el motivo del rechazo
      setMensaje('Listo: el administrador va a revisar tu constancia.')
      form.reset()
      setArchivo(null)
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setEnviando(false)
    }
  }

  return (
    <section className="card" aria-labelledby="constancia-titulo">
      <h2 id="constancia-titulo">Mi constancia</h2>
      {constancia ? (
        <p>
          Subida el {formatearMomento(constancia.subida_en)}.{' '}
          <button type="button" className="btn" onClick={() => setViendo(true)}>Ver mi constancia</button>
        </p>
      ) : (
        <p className="text-secondary">No hay una constancia cargada.</p>
      )}

      {constancia?.motivo_rechazo && pendiente && (
        <div className="note" role="status">
          <Icon name="shield" size={18} />
          <p><strong>El administrador pidió otra constancia.</strong> Motivo: {constancia.motivo_rechazo}</p>
        </div>
      )}

      {pendiente && (
        <form onSubmit={subir}>
          <CertificateInput id="perfil-constancia" required onChange={setArchivo}
            label={constancia ? 'Subir otra constancia' : 'Subir mi constancia'} />
          <button type="submit" className="btn btn-primary" disabled={!archivo || enviando}>
            {enviando ? 'Subiendo…' : 'Subir constancia'}
          </button>
        </form>
      )}

      {mensaje && <p className="success" role="status">{mensaje}</p>}
      <ErrorMessage message={error} />
      {viendo && <DocumentModal title="Mi constancia" load={getMiConstancia} onClose={() => setViendo(false)} />}
    </section>
  )
}
