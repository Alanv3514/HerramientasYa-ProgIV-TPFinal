// Una acción del ADMIN que pide motivo y un segundo clic: suspender, rechazar, reactivar, ocultar
// (RF-05, RF-23, RNF-11). La pantalla decide cuál está abierta, para que nunca haya dos a la vez.
import { useState } from 'react'
import { ConfirmButton } from '../ui/ConfirmButton'

interface Props {
  id: string // para el id del campo: tiene que ser único en la pantalla
  label: string
  confirmLabel: string
  open: boolean
  onOpenChange: (open: boolean) => void
  onConfirm: (motivo: string) => void
}

export function ReasonAction({ id, label, confirmLabel, open, onOpenChange, onConfirm }: Props) {
  const [motivo, setMotivo] = useState('')
  const [error, setError] = useState<string | null>(null)

  function confirmar() {
    // El backend también lo exige; acá se avisa antes de mandar el pedido.
    if (!motivo.trim()) {
      setError('Indicá el motivo.')
      return
    }
    onConfirm(motivo.trim())
  }

  function cambiar(abierto: boolean) {
    setMotivo('')
    setError(null)
    onOpenChange(abierto)
  }

  return (
    <>
      {open && (
        <div className="field">
          <label htmlFor={`motivo-${id}`}>Motivo</label>
          <input
            id={`motivo-${id}`}
            value={motivo}
            maxLength={300}
            autoFocus
            aria-invalid={error ? true : undefined}
            aria-describedby={error ? `motivo-${id}-error` : undefined}
            onChange={(event) => setMotivo(event.target.value)}
          />
          {error && <span id={`motivo-${id}-error`} className="field-error">{error}</span>}
        </div>
      )}
      <ConfirmButton
        label={label}
        confirmLabel={confirmLabel}
        confirming={open}
        onConfirmingChange={cambiar}
        onConfirm={confirmar}
      />
    </>
  )
}
