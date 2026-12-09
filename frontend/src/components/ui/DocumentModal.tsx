// Muestra un archivo privado de la API (por ejemplo, una constancia, #130) en una ventana modal.
// No alcanza con un <img src>: el navegador no manda el token. Se pide con fetch y se muestra con
// una URL local (URL.createObjectURL), que se libera al cerrar.
import { useEffect, useState } from 'react'
import { useFetch } from '../../hooks/useFetch'
import { ErrorMessage } from '../feedback/ErrorMessage'
import { Loading } from '../feedback/Loading'
import { Modal } from './Modal'

interface Props {
  title: string
  load: () => Promise<Blob>
  onClose: () => void
}

export function DocumentModal({ title, load, onClose }: Props) {
  const { data, error, loading } = useFetch(load, [])
  const [url, setUrl] = useState<string | null>(null)

  useEffect(() => {
    if (!data) return
    const local = URL.createObjectURL(data)
    // oxlint-disable-next-line react/set-state-in-effect
    setUrl(local)
    return () => URL.revokeObjectURL(local) // libera la memoria al cerrar
  }, [data])

  return (
    <Modal titleId="documento-titulo" onClose={onClose} wide>
      <h2 id="documento-titulo">{title}</h2>
      {loading && <Loading />}
      <ErrorMessage message={error} />
      {data && url && (
        <>
          {data.type.startsWith('image/') ? (
            <img className="documento" src={url} alt={title} />
          ) : (
            // Si el navegador no muestra PDF adentro de la página, queda el link.
            <object className="documento documento-pdf" data={url} type={data.type} aria-label={title}>
              <p>Este navegador no muestra el PDF acá.</p>
            </object>
          )}
          <p><a href={url} target="_blank" rel="noreferrer">Abrir en otra pestaña</a></p>
        </>
      )}
    </Modal>
  )
}
