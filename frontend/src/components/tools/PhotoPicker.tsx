// Fotos para publicar una herramienta (#143, RF-08): se eligen antes de enviar y viajan con el alta.
// Muestra cómo queda cada una y deja quitarla. La herramienta todavía no existe: no se sube nada hasta publicar.
import { useEffect, useMemo } from 'react'
import { Dropzone } from '../ui/Dropzone'
import { MAX_BYTES, MAX_FOTOS, TIPOS_FOTO } from './photoLimits'

interface Props {
  fotos: File[]
  onChange: (fotos: File[]) => void
  error?: string | null // «Agregá al menos una foto», lo controla el formulario al enviar
}

export function PhotoPicker({ fotos, onChange, error }: Props) {
  // Una dirección temporal del navegador por foto, para la vista previa. Se liberan cuando cambian o al salir.
  const previews = useMemo(() => fotos.map((foto) => URL.createObjectURL(foto)), [fotos])
  useEffect(() => () => previews.forEach((url) => URL.revokeObjectURL(url)), [previews])

  const quedan = MAX_FOTOS - fotos.length

  return (
    <section className="field" aria-labelledby="fotos-nuevas-titulo">
      <h2 id="fotos-nuevas-titulo" className="field-label">Fotos</h2>
      {fotos.length > 0 && (
        <ul className="fotos-grid">
          {fotos.map((foto, i) => (
            <li key={previews[i]}>
              <img className="foto" src={previews[i]} alt={`Foto ${i + 1}: ${foto.name}`} />
              <div className="row">
                <button type="button" className="btn" onClick={() => onChange(fotos.filter((_, j) => j !== i))}>
                  Quitar
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}
      {quedan > 0 ? (
        <Dropzone
          id="herramienta-fotos"
          label={fotos.length === 0 ? 'Agregá de 1 a 3 fotos' : `Podés agregar ${quedan} más`}
          accept={TIPOS_FOTO}
          typeError="Elegí fotos JPG, PNG o WEBP."
          maxBytes={MAX_BYTES}
          maxFiles={quedan}
          clearAfterSelect
          onFiles={(nuevas) => nuevas.length > 0 && onChange([...fotos, ...nuevas])}
          help="JPG, PNG o WEBP de hasta 10 MB cada una. La primera es la que se ve en el catálogo."
        />
      ) : (
        <p className="field-help">Ya elegiste {MAX_FOTOS} fotos: quitá una para cambiarla.</p>
      )}
      {error && <span className="field-error" role="alert">{error}</span>}
    </section>
  )
}
