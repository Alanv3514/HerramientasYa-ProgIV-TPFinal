// Fechas y montos se formatean solo acá, para que se vean igual en todas las pantallas.

// "2026-12-05" o "2026-12-05T10:30:00" → "05/12/2026".
// Se arma a mano desde el texto: new Date("2026-12-05") lo toma como UTC y en Argentina daría el día anterior.
export function formatearFecha(iso: string): string {
  const [anio, mes, dia] = iso.slice(0, 10).split('-')
  return `${dia}/${mes}/${anio}`
}

// Un momento con hora y zona ("2026-12-09T02:21:12Z") → la fecha en la Argentina: "08/12/2026".
// Sin la zona, después de las 21 h se vería el día siguiente (UTC), como en la #95. El backend guarda en UTC:
// si la base devuelve la hora sin zona (PostgreSQL con timestamp sin zona), se le agrega la Z.
export function formatearMomento(iso: string): string {
  const conZona = /([zZ]|[+-]\d\d:?\d\d)$/.test(iso) ? iso : `${iso}Z`
  return new Date(conZona).toLocaleDateString('es-AR', {
    timeZone: 'America/Argentina/Buenos_Aires', day: '2-digit', month: '2-digit', year: 'numeric',
  })
}

// "1500.00" (un Decimal del backend) → "$ 1.500,00".
export function formatearMonto(monto: string | number): string {
  return Number(monto).toLocaleString('es-AR', { style: 'currency', currency: 'ARS' })
}

// "MUY_BUENA" (estado de conservación de la API) → "Muy buena".
const CONSERVACION: Record<string, string> = {
  NUEVA: 'Nueva',
  MUY_BUENA: 'Muy buena',
  BUENA: 'Buena',
  CON_DETALLES: 'Con detalles',
}

export function formatearConservacion(conservacion: string): string {
  return CONSERVACION[conservacion] ?? conservacion
}
