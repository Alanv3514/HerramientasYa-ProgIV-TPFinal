// Fotos del detalle (RF-14): la elegida ocupa el recuadro y las miniaturas permiten cambiarla.
// Sin fotos, la ilustración de reemplazo que llega en fallback.
import { type ReactNode, useState } from 'react'
import { urlDeApi } from '../../api/client'
import type { Foto } from '../../api/types'

interface Props {
  fotos: Foto[]
  nombre: string // para el texto alternativo
  fallback: ReactNode
}

export function PhotoGallery({ fotos, nombre, fallback }: Props) {
  const [elegida, setElegida] = useState(0)
  const actual = fotos[elegida] ?? fotos[0]
  if (!actual) return <>{fallback}</>

  return (
    <>
      <img className="foto" src={urlDeApi(actual.url)} alt={`Foto ${fotos.indexOf(actual) + 1} de ${fotos.length} de ${nombre}`} />
      {fotos.length > 1 && (
        <div className="galeria-miniaturas">
          {fotos.map((f, i) => (
            <button
              key={f.id}
              type="button"
              aria-pressed={f.id === actual.id}
              aria-label={`Ver la foto ${i + 1}`}
              onClick={() => setElegida(i)}
            >
              <img className="foto" src={urlDeApi(f.url)} alt="" />
            </button>
          ))}
        </div>
      )}
    </>
  )
}
