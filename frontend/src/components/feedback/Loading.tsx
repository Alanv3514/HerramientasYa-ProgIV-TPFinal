// «Cargando…» con su indicador. role="status" hace que el lector de pantalla lo anuncie sin interrumpir.
export function Loading({ text = 'Cargando…' }: { text?: string }) {
  return <p className="loading" role="status">{text}</p>
}
