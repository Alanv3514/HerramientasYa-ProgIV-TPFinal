// Mis herramientas (RF-11): las publicaciones del propietario, con su estado, las solicitudes pendientes
// y las acciones para editarlas o cambiarles el estado (RF-09, RF-10).
import { useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { urlDeApi } from '../api/client'
import { editarHerramienta, getMisHerramientas } from '../api/herramientas'
import { P } from '../api/permisos'
import type { EstadoHerramienta, HerramientaRequest, MiHerramienta } from '../api/types'
import { EmptyState } from '../components/feedback/EmptyState'
import { ErrorMessage } from '../components/feedback/ErrorMessage'
import { Loading } from '../components/feedback/Loading'
import { toolArtFor } from '../components/tools/toolArtFor'
import { ToolCard, type ToolCardData } from '../components/tools/ToolCard'
import { ConfirmButton } from '../components/ui/ConfirmButton'
import { useAuth } from '../context/useAuth'
import { useFetch } from '../hooks/useFetch'

const POR_PAGINA = 20 // RNF-07

// Cómo queda la herramienta después de cada cambio, para el mensaje de éxito.
const COMO_QUEDA: Record<EstadoHerramienta, string> = {
  ACTIVA: 'está disponible en el catálogo',
  INACTIVA: 'quedó pausada',
  FUERA_DE_SERVICIO: 'quedó fuera de servicio',
}

// Lo que dibuja la tarjeta. Sin propietario: es quien mira.
function aTarjeta(h: MiHerramienta): ToolCardData {
  return {
    nombre: h.nombre,
    descripcion: h.descripcion,
    categoria: h.categoria.nombre,
    carreras: h.carreras.map((c) => c.nombre),
    conservacion: h.conservacion,
    precio_dia: h.precio_dia,
    deposito: h.deposito,
    estado: h.estado,
    foto: h.fotos[0] ? urlDeApi(h.fotos[0].url) : null,
  }
}

// El PATCH pide el cuerpo completo: se arma con lo que ya trajo la lista y se cambia solo el estado.
function aRequest(h: MiHerramienta, estado: EstadoHerramienta): HerramientaRequest {
  return {
    nombre: h.nombre,
    descripcion: h.descripcion,
    materias: h.materias,
    conservacion: h.conservacion,
    precio_dia: h.precio_dia,
    deposito: h.deposito,
    categoria_id: h.categoria.id,
    carreras: h.carreras.map((c) => c.id),
    estado,
  }
}

function textoSolicitudes(cantidad: number) {
  if (cantidad === 0) return 'Sin solicitudes pendientes'
  return cantidad === 1 ? '1 solicitud pendiente' : `${cantidad} solicitudes pendientes`
}

export function MyToolsPage() {
  const location = useLocation()
  const [pagina, setPagina] = useState(1)
  const [enviando, setEnviando] = useState<number | null>(null) // la herramienta con un cambio en camino
  // El resultado del último cambio de estado. Se muestra en la tarjeta que lo hizo: en el celular,
  // un mensaje arriba de todo queda fuera de la vista y parece que no pasó nada.
  const [aviso, setAviso] = useState<{ id: number; ok: boolean; texto: string } | null>(null)
  // La única confirmación abierta en la pantalla: abrir otra cierra esta.
  const [confirmando, setConfirmando] = useState<{ id: number; estado: EstadoHerramienta } | null>(null)
  // El formulario vuelve acá con el mensaje de lo que guardó (state de navigate).
  const [mensaje, setMensaje] = useState<string | null>(
    (location.state as { mensaje?: string } | null)?.mensaje ?? null,
  )

  // Se pide uno más de los que se muestran: si llega, hay página siguiente (como en el catálogo).
  const { data, error, loading, reload } = useFetch(
    () => getMisHerramientas((pagina - 1) * POR_PAGINA, POR_PAGINA + 1),
    [pagina],
  )
  const herramientas = data?.slice(0, POR_PAGINA) ?? []
  const haySiguiente = (data?.length ?? 0) > POR_PAGINA

  async function cambiarEstado(h: MiHerramienta, estado: EstadoHerramienta) {
    setConfirmando(null)
    setAviso(null)
    setMensaje(null)
    setEnviando(h.id)
    try {
      await editarHerramienta(h.id, aRequest(h, estado))
      setAviso({ id: h.id, ok: true, texto: `«${h.nombre}» ${COMO_QUEDA[estado]}.` })
      reload()
    } catch (e) {
      // Por ejemplo, 400 por RN-11 si tiene alquileres confirmados.
      setAviso({ id: h.id, ok: false, texto: (e as Error).message })
    } finally {
      setEnviando(null)
    }
  }

  return (
    <section className="pagina">
      <span className="kicker">Propietario</span>
      <h1>Mis herramientas</h1>
      <p className="text-secondary">Publicá, editá y pausá tus herramientas. Las pausadas no aparecen en el catálogo.</p>
      {/* btn-primary: el naranja de «Publicar herramienta» ya está en la barra. */}
      <div className="row pagina-acciones">
        <Link to="/mis-herramientas/nueva" className="btn btn-primary">Publicar herramienta</Link>
      </div>

      {/* Lo que guardó el formulario: la página recién se carga, así que arriba se ve. */}
      {mensaje && <p className="success" role="status">{mensaje}</p>}
      <ErrorMessage message={error} />
      {loading && !data && <Loading />}
      {!loading && !error && herramientas.length === 0 && (
        <EmptyState
          title={pagina > 1 ? 'No hay más herramientas' : 'Todavía no publicaste herramientas'}
          icon="tool"
          action={pagina === 1 ? (
            <Link to="/mis-herramientas/nueva" className="btn btn-primary">Publicar herramienta</Link>
          ) : undefined}
        >
          {pagina > 1 ? 'Volvé a la página anterior.' : 'Publicá tu primera herramienta para que otros estudiantes la alquilen.'}
        </EmptyState>
      )}

      {herramientas.length > 0 && (
        <div className="tool-grid">
          {herramientas.map((h) => (
            <ToolCard key={h.id} herramienta={aTarjeta(h)} {...toolArtFor(h.id)}>
              <p className="text-secondary">{textoSolicitudes(h.solicitudes_pendientes)}</p>
              {/* RF-23: el ADMIN la ocultó. El dueño la sigue viendo, con el motivo. */}
              {h.oculta && (
                <p>
                  <span className="chip chip-late">Oculta por moderación</span>
                  {h.motivo_oculta && <span className="text-secondary"> {h.motivo_oculta}</span>}
                </p>
              )}
              <Actions
                herramienta={h}
                enviando={enviando === h.id}
                confirmando={confirmando?.id === h.id ? confirmando.estado : null}
                onConfirmando={(estado) => setConfirmando(estado ? { id: h.id, estado } : null)}
                onCambiar={(estado) => cambiarEstado(h, estado)}
              />
              {aviso?.id === h.id && (aviso.ok
                ? <p className="success" role="status">{aviso.texto}</p>
                : <ErrorMessage message={aviso.texto} />)}
            </ToolCard>
          ))}
        </div>
      )}

      {(pagina > 1 || haySiguiente) && (
        <nav className="paginacion" aria-label="Páginas de mis herramientas">
          <button type="button" onClick={() => setPagina(pagina - 1)} disabled={pagina === 1}>Anterior</button>
          <span aria-current="page">Página {pagina}</span>
          <button type="button" onClick={() => setPagina(pagina + 1)} disabled={!haySiguiente}>Siguiente</button>
        </nav>
      )}
    </section>
  )
}

interface ActionsProps {
  herramienta: MiHerramienta
  enviando: boolean
  confirmando: EstadoHerramienta | null // el cambio que esta tarjeta está confirmando, si hay
  onConfirmando: (estado: EstadoHerramienta | null) => void
  onCambiar: (estado: EstadoHerramienta) => void
}

// Los cambios que piden confirmación (RNF-11): pausar y sacar de servicio la quitan del catálogo.
const CONFIRMAN: { estado: EstadoHerramienta; label: string; confirmLabel: string }[] = [
  { estado: 'INACTIVA', label: 'Pausar', confirmLabel: 'Confirmar pausa' },
  { estado: 'FUERA_DE_SERVICIO', label: 'Fuera de servicio', confirmLabel: 'Confirmar fuera de servicio' },
]

// Editar y pasar a los otros dos estados. El backend controla igual el permiso, la propiedad y RN-11.
function Actions({ herramienta: h, enviando, confirmando, onConfirmando, onCambiar }: ActionsProps) {
  const { can } = useAuth()
  if (!can(P.PUBLICAR_HERRAMIENTAS)) return null
  if (enviando) return <div className="row"><button type="button" disabled>Guardando…</button></div>

  // Mientras confirma un cambio, la tarjeta muestra solo esa confirmación.
  const opciones = CONFIRMAN.filter((o) => o.estado !== h.estado && (!confirmando || o.estado === confirmando))

  return (
    <div className="row">
      {!confirmando && (
        <>
          <Link to={`/mis-herramientas/${h.id}/editar`} className="btn btn-primary">Editar</Link>
          {h.estado !== 'ACTIVA' && <button type="button" onClick={() => onCambiar('ACTIVA')}>Activar</button>}
        </>
      )}
      {opciones.map((o) => (
        <ConfirmButton
          key={o.estado}
          label={o.label}
          confirmLabel={o.confirmLabel}
          confirming={confirmando === o.estado}
          onConfirmingChange={(abierto) => onConfirmando(abierto ? o.estado : null)}
          onConfirm={() => onCambiar(o.estado)}
        />
      ))}
    </div>
  )
}
