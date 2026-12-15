// Fotos de una herramienta propia (RF-08): sumar con el dropzone y borrar con confirmación.
// El tamaño y el tipo se avisan antes de enviar; la API los vuelve a controlar por el contenido (RNF-04).
// #143: la única foto no se borra (la API responde 409): para cambiarla, primero se sube otra.
import { useState } from 'react'
import { urlDeApi } from '../../api/client'
import { borrarFoto, subirFoto } from '../../api/herramientas'
import type { Foto } from '../../api/types'
import { ErrorMessage } from '../feedback/ErrorMessage'
import { ConfirmButton } from '../ui/ConfirmButton'
import { Dropzone } from '../ui/Dropzone'
import { MAX_BYTES, MAX_FOTOS, TIPOS_FOTO } from './photoLimits'

interface Props {
  herramientaId: number
  nombre: string
  fotosIniciales: Foto[]
}

export function PhotoManager({ herramientaId, nombre, fotosIniciales }: Props) {
  const [fotos, setFotos] = useState(fotosIniciales)
  const [enviando, setEnviando] = useState(false)
  const [borrando, setBorrando] = useState<number | null>(null) // el único «Confirmar borrado» abierto
  const [quitando, setQuitando] = useState<number | null>(null) // la foto que se está borrando
  const [error, setError] = useState<string | null>(null)
  const [mensaje, setMensaje] = useState<string | null>(null)

  // Se sube apenas se elige: la vista previa es la foto ya guardada, en la grilla.
  async function subir([archivo]: File[]) {
    if (!archivo) return
    setEnviando(true)
    setError(null)
    setMensaje(null)
    try {
      const nueva = await subirFoto(herramientaId, archivo)
      setFotos((actuales) => [...actuales, nueva])
      setMensaje('Foto subida.')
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
        Hasta {MAX_FOTOS} fotos JPG, PNG o WEBP de 10 MB como máximo. La primera es la que se ve en el catálogo.
      </p>

      {fotos.length > 0 && (
        <ul className="fotos-grid">
          {fotos.map((f, i) => (
            <li key={f.id}>
              <img className="foto" src={urlDeApi(f.url)} alt={`Foto ${i + 1} de ${nombre}`} />
              <div className="row">
                {fotos.length === 1 ? null : quitando === f.id ? <button type="button" disabled>Borrando…</button> : (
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

      {fotos.length === 1 && (
        <p className="field-help">Tiene que tener al menos una foto: para cambiarla, subí otra y después borrá esta.</p>
      )}

      {fotos.length < MAX_FOTOS ? (
        <Dropzone
          id="foto-archivo"
          label={enviando ? 'Subiendo la foto…' : 'Agregar una foto'}
          accept={TIPOS_FOTO}
          typeError="Elegí una foto JPG, PNG o WEBP."
          maxBytes={MAX_BYTES}
          disabled={enviando}
          clearAfterSelect
          onFiles={subir}
          help="Máximo 10 MB. Se sube apenas la elegís."
        />
      ) : (
        <p className="text-secondary">Ya tiene {MAX_FOTOS} fotos: borrá una para subir otra.</p>
      )}

      {mensaje && <p className="success" role="status">{mensaje}</p>}
      <ErrorMessage message={error} />
    </section>
  )
}
