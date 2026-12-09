// Mi perfil → Cambiar contraseña (#129). Pide la actual: la API la verifica.
import { type FormEvent, useState } from 'react'
import { cambiarPassword } from '../../api/auth'
import { ErrorMessage } from '../feedback/ErrorMessage'
import { NewPasswordFields } from './NewPasswordFields'

export function PasswordCard() {
  const [actual, setActual] = useState('')
  const [nueva, setNueva] = useState('')
  const [repetida, setRepetida] = useState('')
  const [enviando, setEnviando] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [cambiada, setCambiada] = useState(false)

  async function cambiar(event: FormEvent) {
    event.preventDefault()
    if (nueva !== repetida) return
    setError(null)
    setCambiada(false)
    setEnviando(true)
    try {
      await cambiarPassword(actual, nueva)
      setActual('')
      setNueva('')
      setRepetida('')
      setCambiada(true)
    } catch (e) {
      setError((e as Error).message) // «La contraseña actual no es correcta»
    } finally {
      setEnviando(false)
    }
  }

  return (
    <form className="card" onSubmit={cambiar} aria-labelledby="password-titulo">
      <h2 id="password-titulo">Cambiar contraseña</h2>
      <div className="field">
        <label htmlFor="password-actual">Contraseña actual</label>
        <input id="password-actual" type="password" value={actual} onChange={(e) => setActual(e.target.value)}
          placeholder="La que usás para ingresar" autoComplete="current-password" required />
      </div>
      <NewPasswordFields idPrefix="password" password={nueva} confirmation={repetida}
        onPasswordChange={setNueva} onConfirmationChange={setRepetida} />
      <div className="row">
        <button type="submit" className="btn btn-primary" disabled={enviando || nueva !== repetida}>
          {enviando ? 'Cambiando…' : 'Cambiar contraseña'}
        </button>
      </div>
      {cambiada && <p className="success" role="status">Listo: la próxima vez ingresá con la contraseña nueva.</p>}
      <ErrorMessage message={error} />
    </form>
  )
}
