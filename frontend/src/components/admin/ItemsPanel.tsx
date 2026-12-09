// ABM de una lista corta con nombre: categorías (RF-06) y carreras (RF-24).
// Las dos funcionan igual; las categorías suman una descripción opcional.
import { type FormEvent, useState } from 'react'
import { useFetch } from '../../hooks/useFetch'
import { EmptyState } from '../feedback/EmptyState'
import { ErrorMessage } from '../feedback/ErrorMessage'
import { Loading } from '../feedback/Loading'
import { ConfirmButton } from '../ui/ConfirmButton'

export interface Item {
  id: number
  nombre: string
  descripcion?: string | null
}

export interface ItemDatos {
  nombre: string
  descripcion: string | null
}

interface Props {
  nombre: string // en singular y minúscula: «categoría», «carrera»
  conDescripcion?: boolean
  maxNombre: number // el mismo límite que el backend: 60 en categorías, 80 en carreras
  ejemplo: string // el placeholder del nombre, por ejemplo «Ej.: Medición»
  cargar: () => Promise<Item[]>
  crear: (datos: ItemDatos) => Promise<unknown>
  editar: (id: number, datos: ItemDatos) => Promise<unknown>
  borrar: (id: number) => Promise<unknown>
}

export function ItemsPanel(
  { nombre, conDescripcion = false, maxNombre, ejemplo, cargar, crear, editar, borrar }: Props,
) {
  const { data, error, loading, reload } = useFetch(cargar, [])
  const [editando, setEditando] = useState<number | null>(null)
  const [borrando, setBorrando] = useState<number | null>(null) // el único «Confirmar borrado» abierto
  // El resultado de la última acción, en la fila que la hizo (por ejemplo, el 409 de una carrera con usuarios).
  const [aviso, setAviso] = useState<{ id: number; ok: boolean; texto: string } | null>(null)
  const [mensaje, setMensaje] = useState<string | null>(null) // el alta, arriba de la lista

  async function quitar(item: Item) {
    setBorrando(null)
    setAviso(null)
    try {
      await borrar(item.id)
      setMensaje(`Se borró «${item.nombre}».`)
      reload()
    } catch (e) {
      // RF-06 y RF-24: no se borra si tiene herramientas o usuarios asociados.
      setAviso({ id: item.id, ok: false, texto: (e as Error).message })
    }
  }

  return (
    <>
      <ItemForm
        idBase={`nueva-${nombre}`}
        conDescripcion={conDescripcion}
        maxNombre={maxNombre}
        ejemplo={ejemplo}
        submitLabel={`Agregar ${nombre}`}
        onSubmit={async (datos) => {
          await crear(datos)
          setMensaje(`Se agregó «${datos.nombre}».`)
          reload()
        }}
      />
      {mensaje && <p className="success" role="status">{mensaje}</p>}

      <ErrorMessage message={error} />
      {loading && !data && <Loading />}
      {!loading && !error && data?.length === 0 && <EmptyState title={`Todavía no hay ninguna ${nombre}`} />}

      {data && data.length > 0 && (
        <ul className="lista">
          {data.map((item) => (
            <li key={item.id}>
              {editando === item.id ? (
                <ItemForm
                  idBase={`editar-${nombre}-${item.id}`}
                  conDescripcion={conDescripcion}
                  maxNombre={maxNombre}
                  inicial={item}
                  submitLabel="Guardar"
                  onCancel={() => setEditando(null)}
                  onSubmit={async (datos) => {
                    await editar(item.id, datos)
                    setEditando(null)
                    setAviso({ id: item.id, ok: true, texto: 'Cambios guardados.' })
                    reload()
                  }}
                />
              ) : (
                <>
                  <span>
                    <strong>{item.nombre}</strong>
                    {item.descripcion && <><br /><span className="text-secondary">{item.descripcion}</span></>}
                  </span>
                  <div className="row">
                    {borrando !== item.id && (
                      <button
                        type="button"
                        onClick={() => {
                          setAviso(null)
                          setEditando(item.id)
                        }}
                      >
                        Editar
                      </button>
                    )}
                    <ConfirmButton
                      label="Borrar"
                      confirmLabel="Confirmar borrado"
                      confirming={borrando === item.id}
                      onConfirmingChange={(abierto) => setBorrando(abierto ? item.id : null)}
                      onConfirm={() => quitar(item)}
                    />
                  </div>
                </>
              )}
              {aviso?.id === item.id && (aviso.ok
                ? <p className="success" role="status">{aviso.texto}</p>
                : <ErrorMessage message={aviso.texto} />)}
            </li>
          ))}
        </ul>
      )}
    </>
  )
}

interface ItemFormProps {
  idBase: string
  conDescripcion: boolean
  maxNombre: number
  ejemplo?: string // solo en el alta: al editar, el campo ya tiene el nombre
  inicial?: Item
  submitLabel: string
  onSubmit: (datos: ItemDatos) => Promise<void>
  onCancel?: () => void
}

// El mismo formulario sirve para el alta y para editar una fila.
function ItemForm(
  { idBase, conDescripcion, maxNombre, ejemplo, inicial, submitLabel, onSubmit, onCancel }: ItemFormProps,
) {
  const [nombreItem, setNombreItem] = useState(inicial?.nombre ?? '')
  const [descripcion, setDescripcion] = useState(inicial?.descripcion ?? '')
  const [error, setError] = useState<string | null>(null)
  const [enviando, setEnviando] = useState(false)

  async function enviar(event: FormEvent) {
    event.preventDefault()
    setError(null)
    setEnviando(true)
    try {
      await onSubmit({ nombre: nombreItem.trim(), descripcion: descripcion.trim() || null })
      if (!inicial) {
        setNombreItem('')
        setDescripcion('')
      }
    } catch (e) {
      setError((e as Error).message) // por ejemplo, 409 si el nombre ya existe
    } finally {
      setEnviando(false)
    }
  }

  return (
    <form className="form-grid" onSubmit={enviar}>
      <div className="field">
        <label htmlFor={`${idBase}-nombre`}>Nombre</label>
        <input
          id={`${idBase}-nombre`}
          value={nombreItem}
          required
          minLength={2}
          maxLength={maxNombre}
          placeholder={ejemplo}
          onChange={(event) => setNombreItem(event.target.value)}
        />
      </div>
      {conDescripcion && (
        <div className="field">
          <label htmlFor={`${idBase}-descripcion`}>Descripción (opcional)</label>
          <input id={`${idBase}-descripcion`} value={descripcion}
            placeholder="Ej.: Instrumentos para medir tensión y corriente" onChange={(event) => setDescripcion(event.target.value)} />
        </div>
      )}
      <div className="row">
        <button type="submit" className="btn btn-primary" disabled={enviando}>
          {enviando ? 'Guardando…' : submitLabel}
        </button>
        {onCancel && <button type="button" onClick={onCancel}>Volver</button>}
      </div>
      <ErrorMessage message={error} />
    </form>
  )
}
