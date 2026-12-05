import { apiFetch } from './client'
import type { CatalogoFiltros, HerramientaCatalogo, HerramientaDetalle } from './types'

// GET /herramientas: catálogo público (RF-12, RF-13). Solo se mandan los filtros con valor.
// URLSearchParams codifica el texto que escribe el usuario (práctica 3).
export const getCatalogo = (filtros: CatalogoFiltros, offset: number, limit: number) => {
  const params = new URLSearchParams()
  for (const [clave, valor] of Object.entries(filtros)) {
    if (valor) params.set(clave, valor)
  }
  params.set('offset', String(offset))
  params.set('limit', String(limit))
  return apiFetch<HerramientaCatalogo[]>(`/herramientas?${params}`)
}

// GET /herramientas/{id}: detalle público con las fechas ocupadas (RF-14).
// Responde 404 si no existe o si está oculta y quien pide no es el dueño (RF-23).
export const getHerramienta = (id: number) => apiFetch<HerramientaDetalle>(`/herramientas/${id}`)
