import { apiFetch, apiFetchPagina } from './client'
import type {
  CatalogoFiltros,
  CreatedResponse,
  Foto,
  HerramientaCatalogo,
  HerramientaDetalle,
  HerramientaModerada,
  HerramientaRequest,
  MiHerramienta,
} from './types'

// GET /herramientas: catálogo público (RF-12, RF-13). Solo se mandan los filtros con valor.
// URLSearchParams codifica el texto que escribe el usuario (práctica 3).
export const getCatalogo = (filtros: CatalogoFiltros, offset: number, limit: number) => {
  const params = new URLSearchParams()
  for (const [clave, valor] of Object.entries(filtros)) {
    if (valor) params.set(clave, valor)
  }
  params.set('offset', String(offset))
  params.set('limit', String(limit))
  // El total con estos filtros llega en X-Total-Count (#84).
  return apiFetchPagina<HerramientaCatalogo>(`/herramientas?${params}`)
}

// GET /herramientas/{id}: detalle público con las fechas ocupadas (RF-14).
// Responde 404 si no existe o si está oculta y quien pide no es el dueño (RF-23).
export const getHerramienta = (id: number) => apiFetch<HerramientaDetalle>(`/herramientas/${id}`)

// GET /me/herramientas: las publicaciones del propietario logueado (RF-11).
// 403 si no tiene PUBLICAR_HERRAMIENTAS o no está VALIDADO (RN-10).
export const getMisHerramientas = (offset: number, limit: number) => {
  const params = new URLSearchParams({ offset: String(offset), limit: String(limit) })
  return apiFetch<MiHerramienta[]>(`/me/herramientas?${params}`)
}

// POST /herramientas: publica una herramienta (RF-07). Responde 201 con el id.
// #143: es un formulario con archivos, porque se publica con sus fotos: de 1 a 3 (RF-08).
export function crearHerramienta(datos: HerramientaRequest, fotos: File[]) {
  const form = new FormData()
  for (const [campo, valor] of Object.entries(datos)) {
    if (campo !== 'carreras' && valor !== null && valor !== undefined) form.append(campo, String(valor))
  }
  for (const carrera of datos.carreras) form.append('carreras', String(carrera)) // un campo por carrera: así llega la lista
  for (const foto of fotos) form.append('fotos', foto)
  return apiFetch<CreatedResponse>('/herramientas', { method: 'POST', body: form })
}

// PATCH /herramientas/{id}: edita y cambia el estado (RF-09, RF-10). Pide el cuerpo completo.
// 403 si no es el dueño (RNF-03); 400 si RN-11 impide pausar o sacar de servicio.
export const editarHerramienta = (id: number, datos: HerramientaRequest) =>
  apiFetch<CreatedResponse>(`/herramientas/${id}`, { method: 'PATCH', body: datos })

// GET /moderacion/herramientas: todas las publicaciones, también las ocultas. Solo el ADMIN (RF-23).
export const getParaModerar = (oculta: '' | 'true' | 'false', q: string, offset: number, limit: number) => {
  const params = new URLSearchParams({ offset: String(offset), limit: String(limit) })
  if (oculta) params.set('oculta', oculta)
  if (q) params.set('q', q)
  return apiFetch<HerramientaModerada[]>(`/moderacion/herramientas?${params}`)
}

// PATCH /herramientas/{id}/moderacion: ocultar pide motivo; al mostrarla, el motivo se borra (RF-23).
export const moderarHerramienta = (id: number, oculta: boolean, motivo?: string) =>
  apiFetch<HerramientaModerada>(`/herramientas/${id}/moderacion`, { method: 'PATCH', body: { oculta, motivo } })

// POST /herramientas/{id}/fotos (RF-08): multipart con el campo «archivo», solo el dueño.
// 400 si no es JPG, PNG o WEBP (se mira el contenido), si pasa los 10 MB o si ya tiene 3 (RNF-04).
export const subirFoto = (herramientaId: number, archivo: File) => {
  const datos = new FormData()
  datos.append('archivo', archivo)
  return apiFetch<Foto>(`/herramientas/${herramientaId}/fotos`, { method: 'POST', body: datos })
}

// DELETE /herramientas/{id}/fotos/{foto_id}: responde 204, sin cuerpo.
export const borrarFoto = (herramientaId: number, fotoId: number) =>
  apiFetch<null>(`/herramientas/${herramientaId}/fotos/${fotoId}`, { method: 'DELETE' })
