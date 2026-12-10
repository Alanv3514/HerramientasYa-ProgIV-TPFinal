// Ingreso con email y contraseña (RF-02). La sesión la arma AuthContext; esta pantalla solo pide los datos.
import { type SubmitEvent, useState } from 'react'
import { Link, Navigate, useLocation } from 'react-router-dom'
import { ErrorMessage } from '../components/feedback/ErrorMessage'
import { Icon } from '../components/icons/Icon'
import { RUTA_PUBLICAR } from '../components/layout/Navbar'
import { useAuth } from '../context/useAuth'

const CATALOGO = '/herramientas'

export function LoginPage() {
  const { isAuthenticated, login } = useAuth()
  const location = useLocation()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [enviando, setEnviando] = useState(false)
  const [error, setError] = useState<string | null>(null)

  // Si vino desde una ruta privada, ProtectedRoute dejó a dónde volver.
  const destino = (location.state as { from?: string } | null)?.from ?? CATALOGO

  // Con sesión no tiene sentido mostrar el login: va al catálogo, o a la ruta privada que lo trajo acá.
  // Es también lo que pasa al ingresar: login() guarda el token, la pantalla se vuelve a dibujar y redirige.
  if (isAuthenticated) return <Navigate to={destino} replace />

  async function handleSubmit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    setError(null)
    setEnviando(true)
    try {
      await login(email, password)
    } catch (e) {
      // 401 «Email o contraseña incorrectos», 403 «Tu cuenta está suspendida», o sin conexión.
      setError((e as Error).message)
      setEnviando(false)
    }
  }

  return (
    <section className="pagina pagina-angosta">
      <span className="kicker">Herramientas Ya</span>
      <h1>Ingresar</h1>
      <p className="text-secondary">Entrá con el email y la contraseña con los que te registraste.</p>
      {/* #142: si llegó desde «Publicar herramienta», le explica por qué está acá. Al ingresar vuelve al formulario. */}
      {destino === RUTA_PUBLICAR && (
        <div className="note" role="status">
          <Icon name="shield" size={18} />
          <p><strong>Ingresá para publicar tu herramienta.</strong> Después de ingresar seguís con el formulario.</p>
        </div>
      )}

      <form className="card" onSubmit={handleSubmit}>
        <div className="field">
          <label htmlFor="login-email">Email</label>
          <input
            id="login-email"
            type="email"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            placeholder="Ej.: nombre@frc.utn.edu.ar"
            autoComplete="email"
            required
            autoFocus
          />
        </div>
        <div className="field">
          <label htmlFor="login-password">Contraseña</label>
          <input
            id="login-password"
            type="password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            placeholder="Tu contraseña"
            autoComplete="current-password"
            required
          />
          <Link to="/recuperar-contrasena" className="field-help">¿Olvidaste tu contraseña?</Link>
        </div>
        <ErrorMessage message={error} />
        <button type="submit" className="btn-primary btn-block" disabled={enviando}>
          {enviando ? 'Ingresando…' : 'Ingresar'}
        </button>
      </form>

      <p className="pie-formulario">
        ¿Todavía no tenés cuenta? <Link to="/registro">Registrate</Link>
      </p>
    </section>
  )
}
