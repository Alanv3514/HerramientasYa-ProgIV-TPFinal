// ¿Olvidaste tu contraseña? (#129, RF-25): pide el email y la API manda un link para elegir otra.
import { type FormEvent, useState } from 'react'
import { Link } from 'react-router-dom'
import { pedirRestablecimiento } from '../api/auth'
import { ErrorMessage } from '../components/feedback/ErrorMessage'

export function ForgotPasswordPage() {
  const [email, setEmail] = useState('')
  const [enviando, setEnviando] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [mensaje, setMensaje] = useState<string | null>(null)

  async function pedir(event: FormEvent) {
    event.preventDefault()
    setError(null)
    setEnviando(true)
    try {
      // El mensaje es el mismo exista o no la cuenta: no revela quién está registrado.
      setMensaje((await pedirRestablecimiento(email.trim())).msg)
    } catch (e) {
      setError((e as Error).message) // 429 si pidió muchas veces seguidas
    } finally {
      setEnviando(false)
    }
  }

  return (
    <section className="pagina pagina-angosta">
      <span className="kicker">Herramientas Ya</span>
      <h1>Restablecer la contraseña</h1>
      <p className="text-secondary">Escribí el email con el que te registraste y te mandamos un link para elegir una nueva.</p>

      {mensaje ? (
        <div className="card">
          <p className="success" role="status">{mensaje}</p>
          <p className="text-secondary">Si no llega, revisá la carpeta de spam.</p>
        </div>
      ) : (
        <form className="card" onSubmit={pedir}>
          <div className="field">
            <label htmlFor="olvido-email">Email</label>
            <input id="olvido-email" type="email" value={email} onChange={(e) => setEmail(e.target.value)}
              placeholder="Ej.: nombre@frc.utn.edu.ar" autoComplete="email" required autoFocus />
          </div>
          <ErrorMessage message={error} />
          <button type="submit" className="btn-primary btn-block" disabled={enviando}>
            {enviando ? 'Enviando…' : 'Enviarme el link'}
          </button>
        </form>
      )}

      <p className="pie-formulario">
        ¿Te acordaste? <Link to="/login">Ingresá</Link>
      </p>
    </section>
  )
}
