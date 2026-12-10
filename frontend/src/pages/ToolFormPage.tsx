// Publicar (RF-07) y editar (RF-09) una herramienta: un solo formulario para las dos cosas,
// como UserFormPage de la cátedra. Con :id en la URL edita; sin él, publica.
import { type SubmitEvent, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { getCarreras } from '../api/carreras'
import { getCategorias } from '../api/categorias'
import { crearHerramienta, editarHerramienta, getHerramienta } from '../api/herramientas'
import type { Conservacion, HerramientaDetalle, HerramientaRequest } from '../api/types'
import { EmptyState } from '../components/feedback/EmptyState'
import { ErrorMessage } from '../components/feedback/ErrorMessage'
import { Loading } from '../components/feedback/Loading'
import { PhotoManager } from '../components/tools/PhotoManager'
import { PhotoPicker } from '../components/tools/PhotoPicker'
import { useAuth } from '../context/useAuth'
import { useFetch } from '../hooks/useFetch'
import { formatearConservacion } from '../utils/formato'

const CONSERVACIONES: Conservacion[] = ['NUEVA', 'MUY_BUENA', 'BUENA', 'CON_DETALLES']

// Lo que se edita en el formulario: todo texto, como llega de los inputs.
interface Valores {
  nombre: string
  descripcion: string
  materias: string
  conservacion: Conservacion | ''
  precio_dia: string
  deposito: string
  categoria_id: string
  carreras: number[]
}

const VACIO: Valores = {
  nombre: '', descripcion: '', materias: '', conservacion: '', precio_dia: '', deposito: '', categoria_id: '', carreras: [],
}

function desdeDetalle(h: HerramientaDetalle): Valores {
  return {
    nombre: h.nombre,
    descripcion: h.descripcion,
    materias: h.materias ?? '',
    conservacion: h.conservacion,
    precio_dia: h.precio_dia,
    deposito: h.deposito,
    categoria_id: String(h.categoria.id),
    carreras: h.carreras.map((c) => c.id),
  }
}

export function ToolFormPage() {
  const { id } = useParams()
  const { user } = useAuth()
  const editando = id !== undefined

  // Al editar se parte de lo que ya tiene la herramienta. Al publicar no hay nada que pedir.
  const { data, error, loading } = useFetch(
    () => (editando ? getHerramienta(Number(id)) : Promise.resolve(null)),
    [id],
  )

  const titulo = editando ? 'Editar herramienta' : 'Publicar herramienta'

  return (
    <section className="pagina pagina-angosta">
      <span className="kicker">Mis herramientas</span>
      <h1>{titulo}</h1>
      <p className="text-secondary">
        {editando
          ? 'Los cambios se ven en el catálogo apenas los guardás.'
          : 'Contá qué es, en qué estado está y para qué carreras sirve. Las fotos se suman después.'}
      </p>

      {loading && <Loading />}
      <ErrorMessage message={error} />
      {/* Ocultar no es proteger: si no es el dueño, el backend responde 403 igual (RNF-03). */}
      {data && user && data.propietario.id !== user.id ? (
        <EmptyState title="Esta herramienta no es tuya" action={<Link to="/mis-herramientas" className="btn">Volver</Link>}>
          Solo podés editar las herramientas que publicaste.
        </EmptyState>
      ) : (
        !loading && !error && (
          // key: si cambia la herramienta, el formulario arranca de nuevo con sus datos.
          <>
            <ToolForm key={id ?? 'nueva'} id={editando ? Number(id) : null} inicial={data ? desdeDetalle(data) : VACIO} />
            {/* Las fotos se suman a una herramienta que ya existe (requisitos §11.7): solo al editar. */}
            {data && <PhotoManager key={`fotos-${data.id}`} herramientaId={data.id} nombre={data.nombre} fotosIniciales={data.fotos} />}
          </>
        )
      )}
    </section>
  )
}

interface FormProps {
  id: number | null // null: publicar
  inicial: Valores
}

function ToolForm({ id, inicial }: FormProps) {
  const navigate = useNavigate()
  const categorias = useFetch(getCategorias, [])
  const carreras = useFetch(getCarreras, [])

  const [v, setV] = useState(inicial)
  const [enviando, setEnviando] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [faltaCarrera, setFaltaCarrera] = useState(false)
  // #143: al publicar, las fotos viajan con el alta. Al editar se manejan aparte (PhotoManager).
  const [fotos, setFotos] = useState<File[]>([])
  const [faltaFoto, setFaltaFoto] = useState(false)

  const cambiar = (clave: keyof Valores) =>
    (event: { target: { value: string } }) => setV({ ...v, [clave]: event.target.value })

  function alternarCarrera(carreraId: number) {
    setFaltaCarrera(false)
    setV({
      ...v,
      carreras: v.carreras.includes(carreraId) ? v.carreras.filter((c) => c !== carreraId) : [...v.carreras, carreraId],
    })
  }

  async function handleSubmit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    setError(null)
    // El navegador no sabe exigir «al menos un checkbox»: se controla acá (la API también lo exige, RF-07).
    if (v.carreras.length === 0) {
      setFaltaCarrera(true)
      return
    }
    // RF-08: se publica con al menos una foto (la API también lo exige).
    if (id === null && fotos.length === 0) {
      setFaltaFoto(true)
      return
    }
    const datos: HerramientaRequest = {
      nombre: v.nombre,
      descripcion: v.descripcion,
      materias: v.materias.trim() || null, // texto libre opcional
      conservacion: v.conservacion as Conservacion, // el select es required
      precio_dia: v.precio_dia, // texto: el backend lo valida como Decimal
      deposito: v.deposito,
      categoria_id: Number(v.categoria_id),
      carreras: v.carreras,
    }
    setEnviando(true)
    try {
      // Al editar no se manda estado: el backend conserva el que tiene. El estado se cambia desde la lista.
      if (id === null) await crearHerramienta(datos, fotos)
      else await editarHerramienta(id, datos)
      const mensaje = id === null ? `Publicaste «${v.nombre}».` : `Guardaste los cambios de «${v.nombre}».`
      navigate('/mis-herramientas', { state: { mensaje } })
    } catch (e) {
      // Por ejemplo, 403 si la cuenta no está habilitada (RN-10) o 422 si un dato no es válido.
      setError((e as Error).message)
      setEnviando(false)
    }
  }

  return (
    <form className="card" onSubmit={handleSubmit}>
      <div className="field">
        <label htmlFor="herramienta-nombre">Nombre</label>
        <input id="herramienta-nombre" value={v.nombre} onChange={cambiar('nombre')}
          placeholder="Ej.: Multímetro UNI-T UT61E+" minLength={2} maxLength={120} required />
      </div>

      <div className="field">
        <label htmlFor="herramienta-descripcion">Descripción</label>
        <textarea id="herramienta-descripcion" value={v.descripcion} onChange={cambiar('descripcion')}
          placeholder="Ej.: True RMS, con puntas de prueba y estuche" maxLength={2000} required />
      </div>

      <div className="form-grid">
        <div className="field">
          <label htmlFor="herramienta-categoria">Categoría</label>
          <select id="herramienta-categoria" value={v.categoria_id} onChange={cambiar('categoria_id')}
            required disabled={categorias.loading || !categorias.data}>
            <option value="" disabled>{categorias.loading ? 'Cargando categorías…' : 'Elegí una categoría'}</option>
            {categorias.data?.map((c) => <option key={c.id} value={c.id}>{c.nombre}</option>)}
          </select>
          <ErrorMessage message={categorias.error} />
        </div>
        <div className="field">
          <label htmlFor="herramienta-conservacion">Estado de conservación</label>
          <select id="herramienta-conservacion" value={v.conservacion} onChange={cambiar('conservacion')} required>
            <option value="" disabled>Elegí cómo está</option>
            {CONSERVACIONES.map((c) => <option key={c} value={c}>{formatearConservacion(c)}</option>)}
          </select>
        </div>
      </div>

      <div className="form-grid">
        <div className="field">
          <label htmlFor="herramienta-precio">Precio por día</label>
          <input id="herramienta-precio" type="number" min="0.01" step="0.01" inputMode="decimal"
            value={v.precio_dia} onChange={cambiar('precio_dia')} placeholder="Ej.: 2500" required />
        </div>
        <div className="field">
          <label htmlFor="herramienta-deposito">Depósito en garantía</label>
          <input id="herramienta-deposito" type="number" min="0" step="0.01" inputMode="decimal"
            value={v.deposito} onChange={cambiar('deposito')} placeholder="Ej.: 15000" required
            aria-describedby="herramienta-deposito-ayuda" />
          <span id="herramienta-deposito-ayuda" className="field-help">Se devuelve si la herramienta vuelve bien.</span>
        </div>
      </div>

      <fieldset className="field" aria-describedby={faltaCarrera ? 'herramienta-carreras-error' : undefined}>
        <legend>¿En qué carreras se usa?</legend>
        <div className="opciones-grid">
          {carreras.data?.map((c) => (
            <label key={c.id} className="check opcion">
              <input type="checkbox" checked={v.carreras.includes(c.id)} onChange={() => alternarCarrera(c.id)} />
              <span>{c.nombre}</span>
            </label>
          ))}
        </div>
        {carreras.loading && <Loading text="Cargando carreras…" />}
        <ErrorMessage message={carreras.error} />
        {faltaCarrera && <span id="herramienta-carreras-error" className="field-error">Elegí al menos una carrera.</span>}
      </fieldset>

      <div className="field">
        <label htmlFor="herramienta-materias">Materias (opcional)</label>
        <input id="herramienta-materias" value={v.materias} onChange={cambiar('materias')}
          placeholder="Ej.: Electrónica I, Taller de soldadura" />
      </div>

      {id === null && (
        <PhotoPicker
          fotos={fotos}
          onChange={(elegidas) => { setFotos(elegidas); setFaltaFoto(false) }}
          error={faltaFoto ? 'Agregá al menos una foto de la herramienta.' : null}
        />
      )}

      <ErrorMessage message={error} />
      <div className="row">
        <button type="submit" className="btn-primary" disabled={enviando}>
          {enviando ? 'Guardando…' : id === null ? 'Publicar herramienta' : 'Guardar cambios'}
        </button>
        <Link to="/mis-herramientas" className="btn">Volver</Link>
      </div>
    </form>
  )
}
