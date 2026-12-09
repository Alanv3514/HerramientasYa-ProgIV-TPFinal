import { apiFetch } from './client'
import type { Historial } from './types'

// GET /me/historial (RF-22): solo los propios. Como propietario son ingresos; como cliente, gastos.
export const getMiHistorial = (como: 'propietario' | 'cliente', offset: number, limit: number) => {
  const params = new URLSearchParams({ como, offset: String(offset), limit: String(limit) })
  return apiFetch<Historial>(`/me/historial?${params}`)
}
