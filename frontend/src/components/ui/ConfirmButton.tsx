// Pide un segundo clic antes de una acción que no se puede deshacer (RNF-11).
// Si la pantalla tiene varios, puede controlar cuál está abierto (confirming y onConfirmingChange),
// para que nunca haya dos «Confirmar» a la vez (#31).
// Con teclado, el foco no se pierde al cambiar de botón: va a «Volver», que es lo que no hace nada (#47).
import { useState } from 'react'

interface Props {
  label: string
  onConfirm: () => void
  confirmLabel?: string // qué se confirma, por ejemplo «Confirmar pausa»
  confirming?: boolean // si viene, lo decide la pantalla
  onConfirmingChange?: (confirming: boolean) => void
}

export function ConfirmButton({ label, onConfirm, confirmLabel = 'Confirmar', confirming, onConfirmingChange }: Props) {
  const [abierto, setAbierto] = useState(false)
  const [volvio, setVolvio] = useState(false) // se apretó «Volver»: el foco regresa al botón original
  const confirmando = confirming ?? abierto

  function cambiar(valor: boolean) {
    setAbierto(valor)
    setVolvio(!valor)
    onConfirmingChange?.(valor)
  }

  // Con key distintas, React crea un botón nuevo en vez de reusar el anterior: si lo reusa, autoFocus no corre.
  if (!confirmando) {
    return <button key="pedir" type="button" onClick={() => cambiar(true)} autoFocus={volvio}>{label}</button>
  }
  return (
    <>
      <button key="confirmar" type="button" className="danger" onClick={onConfirm}>{confirmLabel}</button>
      <button type="button" onClick={() => cambiar(false)} autoFocus>Volver</button>
    </>
  )
}
