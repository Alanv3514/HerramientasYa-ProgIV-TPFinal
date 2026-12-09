// Registro de estudiantes y egresados (RF-01). La cuenta queda PENDIENTE hasta que el ADMIN la valide (RF-04).
import { type SubmitEvent, useState } from 'react'
import { Link, Navigate } from 'react-router-dom'
import { registrar } from '../api/auth'
import { getCarreras } from '../api/carreras'
import type { RolElegible } from '../api/types'
import { CertificateInput } from '../components/certificates/CertificateInput'
import { ErrorMessage } from '../components/feedback/ErrorMessage'
import { Icon } from '../components/icons/Icon'
import { useAuth } from '../context/useAuth'
import { useFetch } from '../hooks/useFetch'

const ROLES: { valor: RolElegible; titulo: string; detalle: string }[] = [
  { valor: 'CLIENTE', titulo: 'Quiero alquilar herramientas', detalle: 'Rol CLIENTE: pedís equipos para tus prácticas.' },
  { valor: 'PROPIETARIO', titulo: 'Quiero publicar herramientas', detalle: 'Rol PROPIETARIO: alquilás los equipos que tenés.' },
]

export function RegisterPage() {
  const { isAuthenticated } = useAuth()
  const carreras = useFetch(getCarreras, [])

  const [nombre, setNombre] = useState('')
  const [apellido, setApellido] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [telefono, setTelefono] = useState('')
  const [carreraId, setCarreraId] = useState('')
  const [legajo, setLegajo] = useState('')
  const [roles, setRoles] = useState<RolElegible[]>([])
  const [constancia, setConstancia] = useState<File | null>(null) // #130: obligatoria

  const [enviando, setEnviando] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [faltaRol, setFaltaRol] = useState(false)
  const [registrado, setRegistrado] = useState(false)

  // Ya tiene sesión: no necesita otra cuenta.
  if (isAuthenticated) return <Navigate to="/herramientas" replace />

  function alternarRol(rol: RolElegible) {
    setFaltaRol(false)
    setRoles((actuales) => (actuales.includes(rol) ? actuales.filter((r) => r !== rol) : [...actuales, rol]))
  }

  async function handleSubmit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    setError(null)
    // El navegador no sabe exigir «al menos un checkbox»: se controla acá (la API también lo exige).
    if (roles.length === 0) {
      setFaltaRol(true)
      return
    }
    if (!constancia) return // el campo ya muestra por qué no sirve el archivo
    setEnviando(true)
    try {
      const datos = { nombre, apellido, email, password, telefono, carrera_id: Number(carreraId), legajo, roles }
      await registrar(datos, constancia)
      setRegistrado(true)
    } catch (e) {
      // Por ejemplo, 409 «El email ya está registrado».
      setError((e as Error).message)
    } finally {
      setEnviando(false)
    }
  }

  if (registrado) {
    return (
      <section className="pagina pagina-angosta">
        <div className="card confirmation" role="status">
          <span className="confirmation-icon"><Icon name="check" size={34} /></span>
          <span className="kicker">Cuenta creada</span>
          <h1>Tu cuenta quedó pendiente de validación</h1>
          <p>
            Un administrador va a revisar tu constancia, tu carrera y tu legajo para confirmar que sos estudiante o egresado.
            Si necesita otra constancia, te lo va a decir en tu perfil.
            Mientras tanto podés ingresar y buscar herramientas, pero todavía no publicar ni pedir alquileres.
          </p>
          <Link to="/login" className="btn btn-primary btn-block">Ingresar</Link>
        </div>
      </section>
    )
  }

  return (
    <section className="pagina pagina-angosta">
      <span className="kicker">Herramientas Ya</span>
      <h1>Crear cuenta</h1>
      <p className="text-secondary">
        Para estudiantes y egresados. Con tu constancia, tu carrera y tu legajo, un administrador valida que seas parte
        de la comunidad.
      </p>

      <form className="card" onSubmit={handleSubmit}>
        <div className="form-grid">
          <div className="field">
            <label htmlFor="registro-nombre">Nombre</label>
            <input id="registro-nombre" value={nombre} onChange={(e) => setNombre(e.target.value)}
              placeholder="Ej.: Sofía" autoComplete="given-name" required autoFocus />
          </div>
          <div className="field">
            <label htmlFor="registro-apellido">Apellido</label>
            <input id="registro-apellido" value={apellido} onChange={(e) => setApellido(e.target.value)}
              placeholder="Ej.: Pérez" autoComplete="family-name" required />
          </div>
        </div>

        <div className="field">
          <label htmlFor="registro-email">Email</label>
          <input id="registro-email" type="email" value={email} onChange={(e) => setEmail(e.target.value)}
            placeholder="Ej.: nombre@frc.utn.edu.ar" autoComplete="email" required />
        </div>

        <div className="field">
          <label htmlFor="registro-password">Contraseña</label>
          <input id="registro-password" type="password" value={password} onChange={(e) => setPassword(e.target.value)}
            placeholder="Mínimo 8 caracteres" autoComplete="new-password" minLength={8} maxLength={72} required
            aria-describedby="registro-password-ayuda" />
          <span id="registro-password-ayuda" className="field-help">Al menos 8 caracteres.</span>
        </div>

        <div className="form-grid">
          <div className="field">
            <label htmlFor="registro-telefono">Teléfono</label>
            <input id="registro-telefono" type="tel" value={telefono} onChange={(e) => setTelefono(e.target.value)}
              placeholder="Ej.: 351 555 1234" autoComplete="tel" required />
          </div>
          <div className="field">
            <label htmlFor="registro-legajo">Legajo</label>
            <input id="registro-legajo" value={legajo} onChange={(e) => setLegajo(e.target.value)}
              placeholder="Ej.: 98765" required />
          </div>
        </div>

        <div className="field">
          <label htmlFor="registro-carrera">Carrera</label>
          <select id="registro-carrera" value={carreraId} onChange={(e) => setCarreraId(e.target.value)}
            required disabled={carreras.loading || !carreras.data}>
            <option value="" disabled>{carreras.loading ? 'Cargando carreras…' : 'Elegí tu carrera'}</option>
            {carreras.data?.map((c) => <option key={c.id} value={c.id}>{c.nombre}</option>)}
          </select>
          <ErrorMessage message={carreras.error} />
        </div>

        {/* #130: la constancia es obligatoria; el ADMIN la revisa antes de validar la cuenta (RF-04). */}
        <CertificateInput id="registro-constancia" label="Constancia de alumno regular o de egreso" required
          onChange={setConstancia} />

        {/* fieldset + legend: el lector de pantalla anuncia la pregunta al entrar en cada opción. */}
        <fieldset className="field" aria-describedby={faltaRol ? 'registro-roles-error' : undefined}>
          <legend>¿Qué querés hacer en Herramientas Ya?</legend>
          {ROLES.map((rol) => (
            <label key={rol.valor} className="check opcion">
              <input type="checkbox" checked={roles.includes(rol.valor)} onChange={() => alternarRol(rol.valor)} />
              <span><strong>{rol.titulo}</strong><br /><span className="text-secondary">{rol.detalle}</span></span>
            </label>
          ))}
          <span className="field-help">Podés elegir los dos, y sumar el otro más adelante desde tu perfil.</span>
          {faltaRol && <span id="registro-roles-error" className="field-error">Elegí al menos una opción.</span>}
        </fieldset>

        <ErrorMessage message={error} />
        <button type="submit" className="btn-cta btn-block" disabled={enviando}>
          {enviando ? 'Creando cuenta…' : 'Crear cuenta'}
        </button>
      </form>

      <p className="pie-formulario">
        ¿Ya tenés cuenta? <Link to="/login">Ingresá</Link>
      </p>
    </section>
  )
}
