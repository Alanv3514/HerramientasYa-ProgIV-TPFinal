// Pide un segundo clic antes de una acción que no se puede deshacer (RNF-11).
// Si la pantalla tiene varios, puede controlar cuál está abierto (confirming y onConfirmingChange),
// para que nunca haya dos «Confirmar» a la vez (#31).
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
  const confirmando = confirming ?? abierto

  function cambiar(valor: boolean) {
    setAbierto(valor)
    onConfirmingChange?.(valor)
  }

  if (!confirmando) {
    return <button type="button" onClick={() => cambiar(true)}>{label}</button>
  }
  return (
    <>
      <button type="button" className="danger" onClick={onConfirm}>{confirmLabel}</button>
      <button type="button" onClick={() => cambiar(false)}>Volver</button>
    </>
  )
}
