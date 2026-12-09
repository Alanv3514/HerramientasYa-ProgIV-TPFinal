// #130: la constancia de alumno regular o de egreso. Solo la ven su dueño y el ADMIN.
import { apiFetch, apiFetchArchivo } from './client'

// GET /me/constancia: el archivo propio.
export const getMiConstancia = () => apiFetchArchivo('/me/constancia')

// PUT /me/constancia: sube otra mientras la cuenta está PENDIENTE (por ejemplo, si el ADMIN la rechazó).
export function subirConstancia(archivo: File) {
  const form = new FormData()
  form.append('constancia', archivo)
  return apiFetch<null>('/me/constancia', { method: 'PUT', body: form })
}

// GET /usuarios/{id}/constancia: solo el ADMIN (RF-04).
export const getConstancia = (usuarioId: number) => apiFetchArchivo(`/usuarios/${usuarioId}/constancia`)

// POST /usuarios/{id}/constancia/rechazo: el ADMIN pide otra con un motivo; la cuenta sigue PENDIENTE.
export const pedirOtraConstancia = (usuarioId: number, motivo: string) =>
  apiFetch<null>(`/usuarios/${usuarioId}/constancia/rechazo`, { method: 'POST', body: { motivo } })
