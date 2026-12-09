// Usuarios (RF-04, RF-05): validar o rechazar a los pendientes, suspender y reactivar.
// Rechazar deja la cuenta SUSPENDIDA con el motivo: los usuarios no tienen un estado «rechazado».
import { useState } from 'react'
import type { EstadoUsuario, UsuarioListado } from '../../api/types'
import { cambiarEstadoUsuario, getUsuarios } from '../../api/usuarios'
import { useAuth } from '../../context/useAuth'
import { useFetch } from '../../hooks/useFetch'
import { EmptyState } from '../feedback/EmptyState'
import { ErrorMessage } from '../feedback/ErrorMessage'
import { Loading } from '../feedback/Loading'
import { StatusChip } from '../ui/StatusChip'
import { ReasonAction } from './ReasonAction'

const POR_PAGINA = 20 // RNF-07

// Para el mensaje de éxito: cómo queda la cuenta después de cada acción.
const RESULTADO: Record<string, string> = {
  validar: 'quedó validado y ya puede operar',
  rechazar: 'quedó rechazado (cuenta suspendida)',
  suspender: 'quedó suspendido',
  reactivar: 'quedó reactivado',
}

export function UsersPanel() {
  const { user } = useAuth()
  const [estado, setEstado] = useState<EstadoUsuario | ''>('PENDIENTE') // lo primero que hay que resolver
  const [pagina, setPagina] = useState(1)
  const [abierta, setAbierta] = useState<string | null>(null) // la única acción con motivo abierta
  const [enviando, setEnviando] = useState<number | null>(null)
  const [aviso, setAviso] = useState<{ ok: boolean; texto: string } | null>(null)

  // Uno más de los que se muestran: si llega, hay página siguiente.
  const { data, error, loading, reload } = useFetch(
    () => getUsuarios(estado, (pagina - 1) * POR_PAGINA, POR_PAGINA + 1),
    [estado, pagina],
  )
  const usuarios = data?.slice(0, POR_PAGINA) ?? []
  const haySiguiente = (data?.length ?? 0) > POR_PAGINA

  async function cambiar(u: UsuarioListado, accion: string, nuevo: EstadoUsuario, motivo?: string) {
    setAbierta(null)
    setAviso(null)
    setEnviando(u.id)
    try {
      await cambiarEstadoUsuario(u.id, nuevo, motivo)
      setAviso({ ok: true, texto: `${u.nombre} ${u.apellido} ${RESULTADO[accion]}.` })
      reload()
    } catch (e) {
      setAviso({ ok: false, texto: (e as Error).message })
    } finally {
      setEnviando(null)
    }
  }

  // Las acciones con motivo comparten la misma forma; cambia el texto y el estado al que pasa.
  function conMotivo(u: UsuarioListado, accion: string, label: string, confirmLabel: string, nuevo: EstadoUsuario) {
    const clave = `${accion}-${u.id}`
    return (
      <ReasonAction
        id={clave}
        label={label}
        confirmLabel={confirmLabel}
        open={abierta === clave}
        onOpenChange={(abrir) => setAbierta(abrir ? clave : null)}
        onConfirm={(motivo) => cambiar(u, accion, nuevo, motivo)}
      />
    )
  }

  return (
    <>
      <div className="field">
        <label htmlFor="filtro-usuarios">Estado</label>
        <select
          id="filtro-usuarios"
          value={estado}
          onChange={(event) => {
            setPagina(1)
            setAviso(null)
            setEstado(event.target.value as EstadoUsuario | '')
          }}
        >
          <option value="PENDIENTE">Pendientes de validación</option>
          <option value="VALIDADO">Validados</option>
          <option value="SUSPENDIDO">Suspendidos</option>
          <option value="">Todos</option>
        </select>
      </div>

      {/* Arriba de la lista: al validar a un pendiente, su fila desaparece del filtro. */}
      {aviso && (aviso.ok ? <p className="success" role="status">{aviso.texto}</p> : <ErrorMessage message={aviso.texto} />)}
      <ErrorMessage message={error} />
      {loading && !data && <Loading />}
      {!loading && !error && usuarios.length === 0 && (
        <EmptyState title={estado === 'PENDIENTE' ? 'No hay usuarios para validar' : 'No hay usuarios con ese estado'} icon="check">
          {pagina > 1 ? 'Volvé a la página anterior.' : 'Cuando alguien se registre, va a aparecer acá.'}
        </EmptyState>
      )}

      {usuarios.length > 0 && (
        <ul className="lista">
          {usuarios.map((u) => (
            <li key={u.id}>
              <span>
                <strong>{u.nombre} {u.apellido}</strong><br />
                {/* RF-04: con la carrera y el legajo se verifica que sea estudiante o egresado. */}
                <span className="text-secondary">{u.email} · {u.carrera.nombre} · Legajo {u.legajo}</span>
              </span>
              <StatusChip estado={u.estado} />
              <div className="row">
                {enviando === u.id ? <button type="button" disabled>Guardando…</button> : (
                  <>
                    {u.estado === 'PENDIENTE' && (
                      <>
                        {!abierta?.endsWith(`-${u.id}`) && (
                          <button type="button" className="btn btn-primary" onClick={() => cambiar(u, 'validar', 'VALIDADO')}>
                            Validar
                          </button>
                        )}
                        {conMotivo(u, 'rechazar', 'Rechazar', 'Confirmar rechazo', 'SUSPENDIDO')}
                      </>
                    )}
                    {/* La API tampoco deja que el admin se suspenda a sí mismo. */}
                    {u.estado === 'VALIDADO' && u.id !== user?.id &&
                      conMotivo(u, 'suspender', 'Suspender', 'Confirmar suspensión', 'SUSPENDIDO')}
                    {u.estado === 'SUSPENDIDO' &&
                      conMotivo(u, 'reactivar', 'Reactivar', 'Confirmar reactivación', 'VALIDADO')}
                  </>
                )}
              </div>
            </li>
          ))}
        </ul>
      )}

      {(pagina > 1 || haySiguiente) && (
        <nav className="paginacion" aria-label="Páginas de usuarios">
          <button type="button" onClick={() => setPagina(pagina - 1)} disabled={pagina === 1}>Anterior</button>
          <span aria-current="page">Página {pagina}</span>
          <button type="button" onClick={() => setPagina(pagina + 1)} disabled={!haySiguiente}>Siguiente</button>
        </nav>
      )}
    </>
  )
}
