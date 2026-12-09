// Usuarios (RF-04, RF-05): validar o rechazar a los pendientes, suspender y reactivar.
// Rechazar deja la cuenta SUSPENDIDA con el motivo: los usuarios no tienen un estado «rechazado».
// #130: antes de validar, el ADMIN abre la constancia; si no sirve, pide otra y la cuenta sigue PENDIENTE.
import { useState } from 'react'
import { getConstancia, pedirOtraConstancia } from '../../api/constancias'
import type { EstadoUsuario, UsuarioListado } from '../../api/types'
import { cambiarEstadoUsuario, getUsuarios } from '../../api/usuarios'
import { useAuth } from '../../context/useAuth'
import { useFetch } from '../../hooks/useFetch'
import { formatearMomento } from '../../utils/formato'
import { EmptyState } from '../feedback/EmptyState'
import { ErrorMessage } from '../feedback/ErrorMessage'
import { Loading } from '../feedback/Loading'
import { DocumentModal } from '../ui/DocumentModal'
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
  const [viendo, setViendo] = useState<UsuarioListado | null>(null) // de quién es la constancia abierta

  // Uno más de los que se muestran: si llega, hay página siguiente.
  const { data, error, loading, reload } = useFetch(
    () => getUsuarios(estado, (pagina - 1) * POR_PAGINA, POR_PAGINA + 1),
    [estado, pagina],
  )
  const usuarios = data?.slice(0, POR_PAGINA) ?? []
  const haySiguiente = (data?.length ?? 0) > POR_PAGINA

  // Hace una acción sobre la fila, con el botón deshabilitado mientras se envía y el resultado arriba.
  async function ejecutar(u: UsuarioListado, accion: () => Promise<unknown>, exito: string) {
    setAbierta(null)
    setAviso(null)
    setEnviando(u.id)
    try {
      await accion()
      setAviso({ ok: true, texto: exito })
      reload()
    } catch (e) {
      setAviso({ ok: false, texto: (e as Error).message })
    } finally {
      setEnviando(null)
    }
  }

  function cambiar(u: UsuarioListado, accion: string, nuevo: EstadoUsuario, motivo?: string) {
    return ejecutar(u, () => cambiarEstadoUsuario(u.id, nuevo, motivo), `${u.nombre} ${u.apellido} ${RESULTADO[accion]}.`)
  }

  // Las acciones con motivo comparten la misma forma; cambia el texto y lo que hacen al confirmar.
  function conMotivo(u: UsuarioListado, accion: string, label: string, confirmLabel: string,
    confirmar: (motivo: string) => void) {
    const clave = `${accion}-${u.id}`
    return (
      <ReasonAction
        id={clave}
        label={label}
        confirmLabel={confirmLabel}
        open={abierta === clave}
        onOpenChange={(abrir) => setAbierta(abrir ? clave : null)}
        onConfirm={confirmar}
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
                <span className="text-secondary">{u.email} · {u.carrera.nombre} · Legajo {u.legajo}</span><br />
                <span className="text-secondary">
                  {!u.constancia ? 'Sin constancia'
                    : u.constancia.motivo_rechazo ? `Se pidió otra constancia: ${u.constancia.motivo_rechazo}`
                    : `Constancia subida el ${formatearMomento(u.constancia.subida_en)}`}
                </span>
              </span>
              <StatusChip estado={u.estado} />
              <div className="row">
                {enviando === u.id ? <button type="button" disabled>Guardando…</button> : (
                  <>
                    {u.constancia && !abierta?.endsWith(`-${u.id}`) && (
                      <button type="button" className="btn" onClick={() => setViendo(u)}>Ver constancia</button>
                    )}
                    {u.estado === 'PENDIENTE' && (
                      <>
                        {!abierta?.endsWith(`-${u.id}`) && (
                          <button type="button" className="btn btn-primary" onClick={() => cambiar(u, 'validar', 'VALIDADO')}>
                            Validar
                          </button>
                        )}
                        {/* Pedir otra no cambia el estado: el usuario la sube desde su perfil (#130). */}
                        {u.constancia && !u.constancia.motivo_rechazo &&
                          conMotivo(u, 'pedir-otra', 'Pedir otra constancia', 'Confirmar pedido', (motivo) =>
                            ejecutar(u, () => pedirOtraConstancia(u.id, motivo),
                              `Se le pidió otra constancia a ${u.nombre} ${u.apellido}.`))}
                        {conMotivo(u, 'rechazar', 'Rechazar', 'Confirmar rechazo',
                          (motivo) => cambiar(u, 'rechazar', 'SUSPENDIDO', motivo))}
                      </>
                    )}
                    {/* La API tampoco deja que el admin se suspenda a sí mismo. */}
                    {u.estado === 'VALIDADO' && u.id !== user?.id &&
                      conMotivo(u, 'suspender', 'Suspender', 'Confirmar suspensión',
                        (motivo) => cambiar(u, 'suspender', 'SUSPENDIDO', motivo))}
                    {u.estado === 'SUSPENDIDO' &&
                      conMotivo(u, 'reactivar', 'Reactivar', 'Confirmar reactivación',
                        (motivo) => cambiar(u, 'reactivar', 'VALIDADO', motivo))}
                  </>
                )}
              </div>
            </li>
          ))}
        </ul>
      )}

      {viendo && (
        <DocumentModal title={`Constancia de ${viendo.nombre} ${viendo.apellido}`}
          load={() => getConstancia(viendo.id)} onClose={() => setViendo(null)} />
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
