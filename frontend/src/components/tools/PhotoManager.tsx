// Fotos de una herramienta propia (RF-08): subir con vista previa y borrar con confirmación.
// El tamaño se avisa antes de enviar; el tipo real y los límites los vuelve a controlar la API (RNF-04).
import { type ChangeEvent, useEffect, useRef, useState } from 'react'
import { urlDeApi } from '../../api/client'
import { borrarFoto, subirFoto } from '../../api/herramientas'
import type { Foto } from '../../api/types'
import { ErrorMessage } from '../feedback/ErrorMessage'
import { ConfirmButton } from '../ui/ConfirmButton'

const MAX_BYTES = 2 * 1024 * 1024 // RNF-04: 2 MB
const MAX_FOTOS = 3 // RF-08
const TIPOS = 'image/jpeg,image/png,image/webp'

function megas(bytes: number) {
  return (bytes / 1024 / 1024).toLocaleString('es-AR', { maximumFractionDigits: 1 })
}

interface Props {
  herramientaId: number
  nombre: string
  fotosIniciales: Foto[]
}

export function PhotoManager({ herramientaId, nombre, fotosIniciales }: Props) {
  const [fotos, setFotos] = useState(fotosIniciales)
  const [archivo, setArchivo] = useState<File | null>(null)
  const [preview, setPreview] = useState<string | null>(null)
  const [enviando, setEnviando] = useState(false)
  const [borrando, setBorrando] = useState<number | null>(null) // el único «Confirmar borrado» abierto
  const [quitando, setQuitando] = useState<number | null>(null) // la foto que se está borrando
  const [error, setError] = useState<string | null>(null)
  const [mensaje, setMensaje] = useState<string | null>(null)
  const input = useRef<HTMLInputElement>(null)

  // La vista previa es una dirección temporal del navegador: se libera cuando cambia o al salir.
  useEffect(() => () => {
    if (preview) URL.revokeObjectURL(preview)
  }, [preview])

  function elegir(event: ChangeEvent<HTMLInputElement>) {
    setError(null)
    setMensaje(null)
    const elegido = event.target.files?.[0] ?? null
    if (elegido && elegido.size > MAX_BYTES) {
      // Se avisa antes de mandarla: no tiene sentido subir 5 MB para recibir un 400.
      setError(`La foto pesa ${megas(elegido.size)} MB: el máximo es 2 MB.`)
      setArchivo(null)
      setPreview(null)
      event.target.value = ''
      return
    }
    setArchivo(elegido)
    setPreview(elegido ? URL.createObjectURL(elegido) : null)
  }

  async function subir() {
    if (!archivo) return
    setEnviando(true)
    setError(null)
    try {
      const nueva = await subirFoto(herramientaId, archivo)
      setFotos([...fotos, nueva])
      setMensaje('Foto subida.')
      setArchivo(null)
      setPreview(null)
      if (input.current) input.current.value = ''
    } catch (e) {
      setError((e as Error).message) // por ejemplo, un texto renombrado a .jpg (RNF-04)
    } finally {
      setEnviando(false)
    }
  }

  async function quitar(foto: Foto) {
    setBorrando(null)
    setError(null)
    setMensaje(null)
    setQuitando(foto.id)
    try {
      await borrarFoto(herramientaId, foto.id)
      setFotos(fotos.filter((f) => f.id !== foto.id))
      setMensaje('Foto borrada.')
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setQuitando(null)
    }
  }

  return (
    <section className="card gestor-fotos" aria-labelledby="fotos-titulo">
      <h2 id="fotos-titulo">Fotos</h2>
      <p className="text-secondary">
        Hasta {MAX_FOTOS} fotos JPG, PNG o WEBP de 2 MB como máximo. La primera es la que se ve en el catálogo.
      </p>

      {fotos.length > 0 && (
        <ul className="fotos-grid">
          {fotos.map((f, i) => (
            <li key={f.id}>
              <img className="foto" src={urlDeApi(f.url)} alt={`Foto ${i + 1} de ${nombre}`} />
              <div className="row">
                {quitando === f.id ? <button type="button" disabled>Borrando…</button> : (
                  <ConfirmButton
                    label="Borrar"
                    confirmLabel="Confirmar borrado"
                    confirming={borrando === f.id}
                    onConfirmingChange={(abierto) => setBorrando(abierto ? f.id : null)}
                    onConfirm={() => quitar(f)}
                  />
                )}
              </div>
            </li>
          ))}
        </ul>
      )}

      {fotos.length < MAX_FOTOS ? (
        <>
          <div className="field">
            <label htmlFor="foto-archivo">Agregar una foto</label>
            <input id="foto-archivo" ref={input} type="file" accept={TIPOS} onChange={elegir} aria-describedby="foto-ayuda" />
            <span id="foto-ayuda" className="field-help">Máximo 2 MB. Te mostramos cómo queda antes de subirla.</span>
          </div>
          {preview && (
            <div className="foto-preview">
              <img className="foto" src={preview} alt="Vista previa de la foto elegida" />
            </div>
          )}
          <div className="row">
            <button type="button" className="btn btn-primary" onClick={subir} disabled={!archivo || enviando}>
              {enviando ? 'Subiendo…' : 'Subir foto'}
            </button>
          </div>
        </>
      ) : (
        <p className="text-secondary">Ya tiene {MAX_FOTOS} fotos: borrá una para subir otra.</p>
      )}

      {mensaje && <p className="success" role="status">{mensaje}</p>}
      <ErrorMessage message={error} />
    </section>
  )
}
