// Zona para arrastrar archivos o elegirlos con un clic (#143). La usan las fotos de una herramienta y la constancia.
// Avisa el tipo, el tamaño y la cantidad antes de enviar; la API igual los controla por el contenido (RNF-04).
// Por dentro es un <input type="file"> de verdad: con teclado se llega con Tab y se abre con Enter o Espacio.
import { type ChangeEvent, type DragEvent, type ReactNode, useRef, useState } from 'react'
import { Icon } from '../icons/Icon'

interface Props {
  id: string
  label: string
  help: ReactNode
  accept: string[] // tipos MIME, por ejemplo ['image/jpeg', 'image/png']
  typeError: string // qué decir si el tipo no sirve: «Elegí una foto JPG, PNG o WEBP.»
  maxBytes: number
  maxFiles?: number // cuántos se pueden elegir de una vez; 1 por defecto
  required?: boolean
  disabled?: boolean
  // Para ir sumando archivos de a uno (las fotos): después de entregarlos, la zona queda vacía otra vez.
  clearAfterSelect?: boolean
  onFiles: (archivos: File[]) => void // solo los válidos; [] si no eligió nada o alguno no sirve
}

function megas(bytes: number) {
  return (bytes / 1024 / 1024).toLocaleString('es-AR', { maximumFractionDigits: 1 })
}

export function Dropzone({
  id, label, help, accept, typeError, maxBytes, maxFiles = 1, required = false, disabled = false,
  clearAfterSelect = false, onFiles,
}: Props) {
  const input = useRef<HTMLInputElement>(null)
  const [error, setError] = useState<string | null>(null)
  const [arrastrando, setArrastrando] = useState(false)
  const [elegidos, setElegidos] = useState<string[]>([]) // los nombres, para mostrar qué quedó elegido

  // Lo mismo para un clic que para un archivo soltado: controla, avisa y entrega.
  function recibir(lista: FileList | null) {
    const archivos = Array.from(lista ?? [])
    let problema: string | null = null
    if (archivos.length > maxFiles) problema = `Podés elegir hasta ${maxFiles} ${maxFiles === 1 ? 'archivo' : 'archivos'}.`
    else {
      const malo = archivos.find((a) => !accept.includes(a.type))
      const pesado = archivos.find((a) => a.size > maxBytes)
      if (malo) problema = typeError
      else if (pesado) problema = `«${pesado.name}» pesa ${megas(pesado.size)} MB: el máximo es ${megas(maxBytes)} MB.`
    }
    setError(problema)
    onFiles(problema ? [] : archivos)
    if (clearAfterSelect && input.current) {
      input.current.value = ''
      setElegidos([])
      return
    }
    setElegidos(problema ? [] : archivos.map((a) => a.name))
    // El navegador también lo marca como inválido: así un formulario required no se envía con ese archivo.
    input.current?.setCustomValidity(problema ?? '')
  }

  function soltar(event: DragEvent<HTMLLabelElement>) {
    event.preventDefault()
    setArrastrando(false)
    if (disabled || !input.current) return
    // Se pasan al input, así el formulario los ve igual que si los hubiera elegido con el clic.
    input.current.files = event.dataTransfer.files
    recibir(event.dataTransfer.files)
  }

  const clases = ['dropzone', arrastrando && 'arrastrando', error && 'con-error', disabled && 'deshabilitada']
    .filter(Boolean).join(' ')

  return (
    <div className="field">
      <span className="field-label" id={`${id}-titulo`}>{label}</span>
      <label
        htmlFor={id}
        className={clases}
        onDragOver={(event) => { event.preventDefault(); if (!disabled) setArrastrando(true) }}
        onDragLeave={() => setArrastrando(false)}
        onDrop={soltar}
      >
        <input
          id={id}
          ref={input}
          className="sr-only"
          type="file"
          accept={accept.join(',')}
          multiple={maxFiles > 1}
          required={required}
          disabled={disabled}
          onChange={(event: ChangeEvent<HTMLInputElement>) => recibir(event.target.files)}
          aria-labelledby={`${id}-titulo`}
          aria-invalid={error ? true : undefined}
          aria-describedby={`${id}-ayuda${error ? ` ${id}-error` : ''}`}
        />
        <Icon name="upload" size={26} />
        <span className="dropzone-texto">
          {elegidos.length > 0
            ? <><b>{elegidos.join(', ')}</b> · hacé clic para cambiar</>
            : <><b>Arrastrá {maxFiles > 1 ? 'los archivos' : 'el archivo'} acá</b> o hacé clic para elegir</>}
        </span>
      </label>
      <span id={`${id}-ayuda`} className="field-help">{help}</span>
      {error && <span id={`${id}-error`} className="field-error" role="alert">{error}</span>}
    </div>
  )
}
