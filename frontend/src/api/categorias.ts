import { apiFetch } from './client'
import type { Categoria, CreatedResponse } from './types'

// Lista pública. Con limit=100 llegan todas: son pocas y las carga el ADMIN (RF-06).
export const getCategorias = () => apiFetch<Categoria[]>('/categorias?limit=100')

// Alta, edición y baja: solo el ADMIN (RF-06). Un nombre repetido da 409.
export interface CategoriaRequest {
  nombre: string
  descripcion: string | null
}

export const crearCategoria = (datos: CategoriaRequest) =>
  apiFetch<CreatedResponse>('/categorias', { method: 'POST', body: datos })

export const editarCategoria = (id: number, datos: CategoriaRequest) =>
  apiFetch<CreatedResponse>(`/categorias/${id}`, { method: 'PATCH', body: datos })

// 400 si tiene herramientas asociadas.
export const borrarCategoria = (id: number) => apiFetch<{ msg: string }>(`/categorias/${id}`, { method: 'DELETE' })
