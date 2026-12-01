// Ilustración de un equipo sobre papel cuadriculado, de la referencia de diseño.
// Se muestra mientras la herramienta no tenga foto (las fotos llegan con #42 y #43). Es decorativa: aria-hidden.
export type ToolDrawing = 'oscilloscope' | 'arduino' | 'multimeter' | 'drill'
export type ToolTone = 'blue' | 'copper' | 'slate' | 'green'

interface Props {
  drawing: ToolDrawing
  tone: ToolTone
}

export function ToolArt({ drawing, tone }: Props) {
  return (
    <div className={`tool-art art-${tone}`} aria-hidden="true">
      <span className="art-grid" />
      {drawing === 'oscilloscope' && (
        <svg viewBox="0 0 220 130">
          <rect x="33" y="20" width="154" height="92" rx="9" className="device-body" />
          <rect x="47" y="34" width="92" height="60" rx="4" className="device-screen" />
          <path d="M52 66h14l8-16 10 34 10-27 7 9h33" className="signal-line" />
          <circle cx="159" cy="48" r="7" className="device-detail" />
          <circle cx="159" cy="72" r="7" className="device-detail" />
          <path d="M51 112v8M169 112v8" className="device-stroke" />
        </svg>
      )}
      {drawing === 'arduino' && (
        <svg viewBox="0 0 220 130">
          <path d="M46 30h126a14 14 0 0 1 14 14v44a14 14 0 0 1-14 14H46a12 12 0 0 1-12-12V42a12 12 0 0 1 12-12Z" className="board-body" />
          <rect x="58" y="47" width="62" height="38" rx="4" className="board-chip" />
          <circle cx="145" cy="52" r="8" className="device-detail" />
          <circle cx="166" cy="52" r="8" className="device-detail" />
          <path d="M49 30v72M128 30v72M48 40h-9M48 52h-9M48 64h-9M48 76h-9M48 88h-9M141 102v9M153 102v9M165 102v9" className="device-stroke" />
        </svg>
      )}
      {drawing === 'multimeter' && (
        <svg viewBox="0 0 220 130">
          <rect x="72" y="12" width="76" height="106" rx="11" className="device-body" />
          <rect x="83" y="26" width="54" height="29" rx="3" className="device-screen" />
          <path d="m91 43 8-6 7 9 9-13 13 10" className="signal-line" />
          <circle cx="110" cy="78" r="17" className="dial" />
          <path d="m110 78 8-10M83 103h14M123 103h14" className="device-stroke" />
        </svg>
      )}
      {drawing === 'drill' && (
        <svg viewBox="0 0 220 130">
          <path d="M38 39h102c17 0 31 12 31 27v7H68L54 61H38V39Z" className="device-body" />
          <path d="M78 73h45l-9 48H84Z" className="device-body" />
          <path d="M171 59h22v17h-22M193 64h18" className="device-stroke" />
          <circle cx="142" cy="57" r="8" className="device-detail" />
          <path d="M91 84h23M88 96h23" className="device-stroke" />
        </svg>
      )}
      <span className="art-label">EQUIPO VERIFICADO</span>
    </div>
  )
}
