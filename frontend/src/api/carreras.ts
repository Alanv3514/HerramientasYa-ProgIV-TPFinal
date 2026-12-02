import { apiFetch } from './client'
import type { Carrera } from './types'

// Lista pública. La API pagina de a 20: con limit=100 llegan todas (son pocas y las carga el ADMIN, RF-24).
export const getCarreras = () => apiFetch<Carrera[]>('/carreras?limit=100')
