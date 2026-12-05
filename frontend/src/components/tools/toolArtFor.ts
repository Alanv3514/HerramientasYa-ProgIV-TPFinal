// Qué ilustración le toca a cada herramienta mientras no tenga foto (#42 y #43).
// Depende del id: la grilla no se ve repetida y una herramienta se ve igual en el catálogo y en el detalle.
import type { ToolDrawing, ToolTone } from './ToolArt'

const DRAWINGS: ToolDrawing[] = ['oscilloscope', 'arduino', 'multimeter', 'drill']
const TONES: ToolTone[] = ['blue', 'copper', 'slate', 'green']

export function toolArtFor(id: number): { drawing: ToolDrawing; tone: ToolTone } {
  return { drawing: DRAWINGS[id % DRAWINGS.length], tone: TONES[id % TONES.length] }
}
