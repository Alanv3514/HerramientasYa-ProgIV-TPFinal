import { apiFetch } from './client'
import type { Categoria } from './types'

// Lista pública. Con limit=100 llegan todas: son pocas y las carga el ADMIN (RF-06).
export const getCategorias = () => apiFetch<Categoria[]>('/categorias?limit=100')
