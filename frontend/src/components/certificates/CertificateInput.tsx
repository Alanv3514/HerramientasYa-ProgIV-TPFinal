// Campo para elegir la constancia de alumno regular o de egreso (#130). Lo usan el registro y Mi perfil.
// #143: se arrastra o se elige con un clic (Dropzone), que avisa el tamaño y el tipo antes de enviar.
// La API igual los controla por el contenido (RNF-04).
import { Dropzone } from '../ui/Dropzone'

const MAX_BYTES = 10 * 1024 * 1024 // el mismo límite que la API
const TIPOS = ['application/pdf', 'image/jpeg', 'image/png', 'image/webp']

interface Props {
  id: string
  label: string
  required?: boolean
  onChange: (archivo: File | null) => void // null si no eligió nada o el archivo no sirve
}

export function CertificateInput({ id, label, required = false, onChange }: Props) {
  return (
    <Dropzone
      id={id}
      label={label}
      accept={TIPOS}
      typeError="Elegí un PDF o una imagen JPG, PNG o WEBP."
      maxBytes={MAX_BYTES}
      required={required}
      onFiles={(archivos) => onChange(archivos[0] ?? null)}
      help={<>
        Certificado de alumno regular o, si te recibiste, título, título en trámite, analítico o matrícula.
        PDF o imagen de hasta 10 MB. Solo lo ve el administrador.
      </>}
    />
  )
}
