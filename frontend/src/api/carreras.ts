import { apiFetch } from './client'
import type { Carrera, CreatedResponse } from './types'

// Lista pública. La API pagina de a 20: con limit=100 llegan todas (son pocas y las carga el ADMIN, RF-24).
export const getCarreras = () => apiFetch<Carrera[]>('/carreras?limit=100')

// Alta, edición y baja: solo el ADMIN (RF-24). Un nombre repetido da 409.
export const crearCarrera = (nombre: string) =>
  apiFetch<CreatedResponse>('/carreras', { method: 'POST', body: { nombre } })

export const editarCarrera = (id: number, nombre: string) =>
  apiFetch<CreatedResponse>(`/carreras/${id}`, { method: 'PATCH', body: { nombre } })

// 409 si tiene usuarios o herramientas asociadas.
export const borrarCarrera = (id: number) => apiFetch<{ msg: string }>(`/carreras/${id}`, { method: 'DELETE' })
