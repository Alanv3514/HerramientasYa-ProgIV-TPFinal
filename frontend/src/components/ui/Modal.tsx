// Ventana modal accesible: fondo oscuro, título enlazado, cierre con Escape, con clic afuera y con la X.
// Al cerrarse devuelve el foco al botón que la abrió, así quien navega con teclado no se pierde.
import { type ReactNode, useEffect, useRef, useState } from 'react'
import { Icon } from '../icons/Icon'

interface Props {
  titleId: string // id del título que está adentro (aria-labelledby)
  onClose: () => void
  children: ReactNode
}

export function Modal({ titleId, onClose, children }: Props) {
  // Se guarda en un ref para que el efecto no se vuelva a suscribir cada vez que el padre se dibuja.
  const onCloseRef = useRef(onClose)
  useEffect(() => {
    onCloseRef.current = onClose
  })

  // Quién tenía el foco al abrir. Se lee en el primer render, antes de que un autoFocus de adentro lo mueva.
  const [anterior] = useState(() => document.activeElement as HTMLElement | null)
  const devolverFoco = useRef<number | undefined>(undefined)

  useEffect(() => {
    // En desarrollo, StrictMode desmonta y vuelve a montar enseguida: si vuelve a montar, se cancela la devolución.
    window.clearTimeout(devolverFoco.current)
    const alApretar = (event: KeyboardEvent) => {
      if (event.key === 'Escape') onCloseRef.current()
    }
    document.addEventListener('keydown', alApretar)
    return () => {
      document.removeEventListener('keydown', alApretar)
      devolverFoco.current = window.setTimeout(() => anterior?.focus())
    }
  }, [anterior])

  return (
    // Clic en el fondo: cierra. El clic adentro no llega al fondo (stopPropagation).
    <div className="modal-backdrop" role="presentation" onMouseDown={onClose}>
      <div
        className="modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby={titleId}
        onMouseDown={(event) => event.stopPropagation()}
      >
        <button type="button" className="icon-button modal-close" onClick={onClose} aria-label="Cerrar">
          <Icon name="close" />
        </button>
        {children}
      </div>
    </div>
  )
}
