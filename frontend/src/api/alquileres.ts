import { apiFetch } from './client'
import type { AlquilerDetalle, AlquilerListado, CreatedResponse, EstadoAlquiler } from './types'

// Transiciones que hace el propietario (RF-16). Cada una es una ruta: POST /alquileres/{id}/confirmar.
export type Transicion = 'confirmar' | 'rechazar' | 'entregar' | 'devolver'

// Fechas "aaaa-mm-dd". El costo definitivo lo calcula y guarda el backend (RN-05).
export const solicitarAlquiler = (herramienta_id: number, fecha_inicio: string, fecha_fin: string) =>
  apiFetch<CreatedResponse>('/alquileres', { method: 'POST', body: { herramienta_id, fecha_inicio, fecha_fin } })

export const getAlquileres = (
  como: 'cliente' | 'propietario', estado: EstadoAlquiler | '', offset: number, limit: number,
) => {
  const params = new URLSearchParams({ como, offset: String(offset), limit: String(limit) })
  if (estado) params.set('estado', estado)
  return apiFetch<AlquilerListado[]>(`/alquileres?${params}`)
}

// Solo para las dos partes del alquiler: a cualquier otro la API le responde 403.
export const getAlquiler = (id: number) => apiFetch<AlquilerDetalle>(`/alquileres/${id}`)

export const cambiarEstado = (id: number, transicion: Transicion) =>
  apiFetch<unknown>(`/alquileres/${id}/${transicion}`, { method: 'POST' })
