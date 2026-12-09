// Ventana modal accesible: fondo oscuro, título enlazado, cierre con Escape, con clic afuera y con la X.
// El foco entra al abrirse, Tab no sale de la ventana y al cerrarse vuelve al botón que la abrió (RNF-10).
import { type ReactNode, useEffect, useRef, useState } from 'react'
import { Icon } from '../icons/Icon'

// Lo que se puede alcanzar con Tab adentro de la ventana.
const ENFOCABLES = [
  'a[href]', 'button:not([disabled])', 'input:not([disabled])', 'select:not([disabled])', 'textarea:not([disabled])',
].join(', ')

interface Props {
  titleId: string // id del título que está adentro (aria-labelledby)
  onClose: () => void
  children: ReactNode
  wide?: boolean // más ancha, para mostrar un documento (#130)
}

export function Modal({ titleId, onClose, children, wide = false }: Props) {
  // Se guarda en un ref para que el efecto no se vuelva a suscribir cada vez que el padre se dibuja.
  const onCloseRef = useRef(onClose)
  useEffect(() => {
    onCloseRef.current = onClose
  })

  // Quién tenía el foco al abrir. Se lee en el primer render, antes de que un autoFocus de adentro lo mueva.
  const [anterior] = useState(() => document.activeElement as HTMLElement | null)
  const devolverFoco = useRef<number | undefined>(undefined)
  const ventana = useRef<HTMLDivElement>(null)

  useEffect(() => {
    // En desarrollo, StrictMode desmonta y vuelve a montar enseguida: si vuelve a montar, se cancela la devolución.
    window.clearTimeout(devolverFoco.current)
    // Si ningún campo de adentro tiene autoFocus, el foco va a la ventana: si no, quedaría detrás del fondo.
    if (!ventana.current?.contains(document.activeElement)) ventana.current?.focus()
    const alApretar = (event: KeyboardEvent) => {
      if (event.key === 'Escape') onCloseRef.current()
      if (event.key !== 'Tab' || !ventana.current) return
      // Tab en el último control vuelve al primero, y Shift+Tab en el primero va al último.
      const enfocables = [...ventana.current.querySelectorAll<HTMLElement>(ENFOCABLES)]
      const primero = enfocables[0]
      const ultimo = enfocables[enfocables.length - 1]
      const actual = document.activeElement
      if (event.shiftKey && (actual === primero || actual === ventana.current)) {
        event.preventDefault()
        ultimo?.focus()
      } else if (!event.shiftKey && actual === ultimo) {
        event.preventDefault()
        primero?.focus()
      }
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
        ref={ventana}
        className={wide ? 'modal modal-ancho' : 'modal'}
        role="dialog"
        tabIndex={-1} // recibe el foco al abrir, pero Tab no se detiene en ella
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
