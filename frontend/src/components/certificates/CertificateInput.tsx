// Campo para elegir la constancia de alumno regular o de egreso (#130). Lo usan el registro y Mi perfil.
// Avisa el tamaño y el tipo antes de enviar; la API igual los controla por el contenido (RNF-04).
import { type ChangeEvent, useState } from 'react'

const MAX_BYTES = 2 * 1024 * 1024 // el mismo límite que la API
const TIPOS = ['application/pdf', 'image/jpeg', 'image/png', 'image/webp']

interface Props {
  id: string
  label: string
  required?: boolean
  onChange: (archivo: File | null) => void // null si no eligió nada o el archivo no sirve
}

export function CertificateInput({ id, label, required = false, onChange }: Props) {
  const [error, setError] = useState<string | null>(null)

  function elegir(event: ChangeEvent<HTMLInputElement>) {
    const archivo = event.target.files?.[0] ?? null
    let problema: string | null = null
    if (archivo && !TIPOS.includes(archivo.type)) problema = 'Elegí un PDF o una imagen JPG, PNG o WEBP.'
    else if (archivo && archivo.size > MAX_BYTES) {
      problema = `El archivo pesa ${(archivo.size / 1024 / 1024).toFixed(1)} MB: el máximo es 2 MB.`
    }
    setError(problema)
    onChange(problema ? null : archivo)
    // El navegador también lo marca como inválido, así el formulario no se envía con ese archivo.
    event.target.setCustomValidity(problema ?? '')
  }

  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      <input id={id} type="file" accept={TIPOS.join(',')} onChange={elegir} required={required}
        aria-invalid={error ? true : undefined} aria-describedby={`${id}-ayuda${error ? ` ${id}-error` : ''}`} />
      <span id={`${id}-ayuda`} className="field-help">
        Certificado de alumno regular o, si te recibiste, título, título en trámite, analítico o matrícula.
        PDF o imagen de hasta 2 MB. Solo lo ve el administrador.
      </span>
      {error && <span id={`${id}-error`} className="field-error">{error}</span>}
    </div>
  )
}
