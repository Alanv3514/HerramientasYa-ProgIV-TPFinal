import { apiFetch } from './client'
import type { EstadoUsuario, Me, PerfilRequest, Reputacion, RolElegible, UsuarioListado } from './types'

export const getMe = () => apiFetch<Me>('/me')

// PATCH /me (RF-03): nombre, apellido y teléfono. Email, legajo y carrera no se cambian.
export const editarPerfil = (datos: PerfilRequest) => apiFetch<null>('/me', { method: 'PATCH', body: datos })

// POST /me/roles (RF-03): suma CLIENTE o PROPIETARIO. Después hay que pedir de nuevo los permisos.
export const sumarRol = (rol: RolElegible) => apiFetch<null>('/me/roles', { method: 'POST', body: { rol } })

// GET /usuarios: solo el ADMIN (RF-04). Sin estado, llegan todos.
export const getUsuarios = (estado: EstadoUsuario | '', offset: number, limit: number) => {
  const params = new URLSearchParams({ offset: String(offset), limit: String(limit) })
  if (estado) params.set('estado', estado)
  return apiFetch<UsuarioListado[]>(`/usuarios?${params}`)
}

// PATCH /usuarios/{id}/estado (RF-04, RF-05). Para suspender o reactivar el motivo es obligatorio.
// Responde 204, sin cuerpo.
export const cambiarEstadoUsuario = (id: number, estado: EstadoUsuario, motivo?: string) =>
  apiFetch<null>(`/usuarios/${id}/estado`, { method: 'PATCH', body: { estado, motivo } })

// GET /usuarios/{id}/reputacion: pública (RF-21). 404 si el usuario no existe.
export const getReputacion = (id: number) => apiFetch<Reputacion>(`/usuarios/${id}/reputacion`)
