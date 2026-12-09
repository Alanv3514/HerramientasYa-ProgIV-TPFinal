// Mi perfil (RF-03): mis datos, mi constancia (#130), sumar el rol que no tengo y mi reputación (RF-21).
import { type FormEvent, useState } from 'react'
import { Link } from 'react-router-dom'
import type { Me, RolElegible } from '../api/types'
import { editarPerfil, getReputacion, sumarRol } from '../api/usuarios'
import { PasswordCard } from '../components/account/PasswordCard'
import { CertificateCard } from '../components/certificates/CertificateCard'
import { ErrorMessage } from '../components/feedback/ErrorMessage'
import { Loading } from '../components/feedback/Loading'
import { ReputationSummary } from '../components/reviews/ReputationSummary'
import { ConfirmButton } from '../components/ui/ConfirmButton'
import { StatusChip } from '../components/ui/StatusChip'
import { useAuth } from '../context/useAuth'
import { useFetch } from '../hooks/useFetch'

// Qué habilita cada rol, para decidir si sumarlo.
const ROLES: { rol: RolElegible; nombre: string; habilita: string }[] = [
  { rol: 'CLIENTE', nombre: 'cliente', habilita: 'Pedir herramientas en alquiler.' },
  { rol: 'PROPIETARIO', nombre: 'propietario', habilita: 'Publicar tus herramientas y responder solicitudes.' },
]

export function ProfilePage() {
  const { user } = useAuth()
  // ProtectedRoute espera a que cargue la sesión: acá ya hay usuario.
  if (!user) return null

  return (
    <section className="pagina pagina-angosta">
      <span className="kicker">Mi cuenta</span>
      <h1>Mi perfil</h1>
      <p><StatusChip estado={user.estado} /></p>
      {/* key: si la sesión cambia (por ejemplo, otro usuario), el formulario arranca con sus datos. */}
      <ProfileForm key={user.id} user={user} />
      <CertificateCard user={user} />
      <RolesCard user={user} />
      <PasswordCard />
      <MyReputation usuarioId={user.id} />
    </section>
  )
}

function ProfileForm({ user }: { user: Me }) {
  const { refreshSession } = useAuth()
  const [nombre, setNombre] = useState(user.nombre)
  const [apellido, setApellido] = useState(user.apellido)
  const [telefono, setTelefono] = useState(user.telefono)
  const [enviando, setEnviando] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [guardado, setGuardado] = useState(false)

  async function guardar(event: FormEvent) {
    event.preventDefault()
    setError(null)
    setGuardado(false)
    setEnviando(true)
    try {
      await editarPerfil({ nombre: nombre.trim(), apellido: apellido.trim(), telefono: telefono.trim() })
      await refreshSession() // la barra muestra las iniciales nuevas
      setGuardado(true)
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setEnviando(false)
    }
  }

  return (
    <form className="card" onSubmit={guardar} aria-labelledby="datos-titulo">
      <h2 id="datos-titulo">Mis datos</h2>
      {/* Lo que identifica al estudiante no se cambia desde acá: lo verificó el ADMIN (RF-04). */}
      <dl className="summary">
        <div><dt>Email</dt><dd>{user.email}</dd></div>
        <div><dt>Carrera</dt><dd>{user.carrera.nombre}</dd></div>
        <div><dt>Legajo</dt><dd>{user.legajo}</dd></div>
      </dl>
      <div className="form-grid">
        <div className="field">
          <label htmlFor="perfil-nombre">Nombre</label>
          <input id="perfil-nombre" value={nombre} onChange={(e) => setNombre(e.target.value)} autoComplete="given-name" required />
        </div>
        <div className="field">
          <label htmlFor="perfil-apellido">Apellido</label>
          <input id="perfil-apellido" value={apellido} onChange={(e) => setApellido(e.target.value)} autoComplete="family-name" required />
        </div>
      </div>
      <div className="field">
        <label htmlFor="perfil-telefono">Teléfono</label>
        <input id="perfil-telefono" type="tel" value={telefono} onChange={(e) => setTelefono(e.target.value)} autoComplete="tel"
          placeholder="Ej.: 351 555 1234" required />
        <span className="field-help">Lo ve quien te alquila o te pide una herramienta, para coordinar la entrega.</span>
      </div>
      <div className="row">
        <button type="submit" className="btn btn-primary" disabled={enviando}>{enviando ? 'Guardando…' : 'Guardar cambios'}</button>
      </div>
      {guardado && <p className="success" role="status">Datos guardados.</p>}
      <ErrorMessage message={error} />
    </form>
  )
}

function RolesCard({ user }: { user: Me }) {
  const { refreshSession } = useAuth()
  const [abierto, setAbierto] = useState<RolElegible | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [mensaje, setMensaje] = useState<string | null>(null)
  const [enviando, setEnviando] = useState<RolElegible | null>(null) // el rol que se está sumando
  const faltan = ROLES.filter((r) => !user.roles.includes(r.rol))

  async function sumar(rol: RolElegible, nombre: string) {
    setAbierto(null)
    setError(null)
    setEnviando(rol)
    try {
      await sumarRol(rol)
      await refreshSession() // RF-03: llegan los permisos nuevos y el menú se actualiza
      setMensaje(`Ahora también sos ${nombre}.`)
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setEnviando(null)
    }
  }

  return (
    <section className="card" aria-labelledby="roles-titulo">
      <h2 id="roles-titulo">Mis roles</h2>
      <p>{user.roles.map((r) => r.toLowerCase()).join(' y ')}</p>
      {faltan.map((r) => (
        <div key={r.rol}>
          <p className="text-secondary">Como {r.nombre}: {r.habilita}</p>
          {/* Sumar un rol no se deshace desde la app: por eso pide confirmación. */}
          <div className="row">
            {/* Mientras se envía, un botón deshabilitado: así no se manda dos veces. */}
            {enviando === r.rol ? <button type="button" disabled>Guardando…</button> : (
              <ConfirmButton
                label={`Sumar el rol ${r.nombre}`}
                confirmLabel={`Confirmar: ser ${r.nombre}`}
                confirming={abierto === r.rol}
                onConfirmingChange={(abrir) => setAbierto(abrir ? r.rol : null)}
                onConfirm={() => sumar(r.rol, r.nombre)}
              />
            )}
          </div>
        </div>
      ))}
      {mensaje && <p className="success" role="status">{mensaje}</p>}
      <ErrorMessage message={error} />
    </section>
  )
}

function MyReputation({ usuarioId }: { usuarioId: number }) {
  const { data, error, loading } = useFetch(() => getReputacion(usuarioId), [usuarioId])
  return (
    <section className="card" aria-labelledby="reputacion-titulo">
      <h2 id="reputacion-titulo">Mi reputación</h2>
      {loading && !data && <Loading />}
      <ErrorMessage message={error} />
      {data && <ReputationSummary reputacion={data} />}
      <p><Link to={`/usuarios/${usuarioId}`}>Ver cómo la ven los demás</Link></p>
    </section>
  )
}
