// La pantalla del link del email (#129, RF-25): elegir la contraseña nueva y entrar directo.
import { type FormEvent, useEffect, useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { restablecerPassword } from '../api/auth'
import { NewPasswordFields } from '../components/account/NewPasswordFields'
import { ErrorMessage } from '../components/feedback/ErrorMessage'
import { useAuth } from '../context/useAuth'

export function ResetPasswordPage() {
  const { loginWithToken } = useAuth()
  const navigate = useNavigate()
  const [params, setParams] = useSearchParams()
  // Se lee una vez y se guarda: abajo se saca de la URL.
  const [token] = useState(() => params.get('token') ?? '')
  const [password, setPassword] = useState('')
  const [repetida, setRepetida] = useState('')
  const [enviando, setEnviando] = useState(false)
  const [error, setError] = useState<string | null>(null)

  // El token no queda en la barra ni en el historial del navegador.
  useEffect(() => {
    if (params.has('token')) setParams({}, { replace: true })
  }, [params, setParams])

  async function guardar(event: FormEvent) {
    event.preventDefault()
    if (password !== repetida) return
    setError(null)
    setEnviando(true)
    try {
      const { token: jwt } = await restablecerPassword(token, password)
      loginWithToken(jwt)
      navigate('/herramientas', { replace: true })
    } catch (e) {
      // «El link no es válido o ya venció» o «Tu cuenta está suspendida».
      setError((e as Error).message)
      setEnviando(false)
    }
  }

  if (!token) {
    return (
      <section className="pagina pagina-angosta">
        <h1>Restablecer la contraseña</h1>
        <div className="card">
          <p>Este link no trae el código para restablecer la contraseña.</p>
          <Link to="/recuperar-contrasena">Pedí un link nuevo</Link>
        </div>
      </section>
    )
  }

  return (
    <section className="pagina pagina-angosta">
      <span className="kicker">Herramientas Ya</span>
      <h1>Elegí tu contraseña nueva</h1>
      <p className="text-secondary">Al guardarla, entrás directo. El link sirve una sola vez.</p>

      <form className="card" onSubmit={guardar}>
        <NewPasswordFields idPrefix="restablecer" password={password} confirmation={repetida}
          onPasswordChange={setPassword} onConfirmationChange={setRepetida} />
        <ErrorMessage message={error} />
        <button type="submit" className="btn-primary btn-block" disabled={enviando || password !== repetida}>
          {enviando ? 'Guardando…' : 'Guardar e ingresar'}
        </button>
      </form>

      <p className="pie-formulario">
        ¿El link venció? <Link to="/recuperar-contrasena">Pedí uno nuevo</Link>
      </p>
    </section>
  )
}
