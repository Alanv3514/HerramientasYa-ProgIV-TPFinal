import { apiFetch } from './client'
import type { CreatedResponse, LoginResponse, RegistroRequest } from './types'

export const login = (email: string, password: string) =>
  apiFetch<LoginResponse>('/auth/login', { method: 'POST', body: { email, password } })

// RF-01: crea la cuenta en estado PENDIENTE. No inicia sesión.
// #130: es un formulario con archivo, porque lleva la constancia de alumno regular o de egreso.
export function registrar(datos: RegistroRequest, constancia: File) {
  const form = new FormData()
  for (const [campo, valor] of Object.entries(datos)) {
    if (campo !== 'roles') form.append(campo, String(valor))
  }
  for (const rol of datos.roles) form.append('roles', rol) // un campo por rol: así llega la lista
  form.append('constancia', constancia)
  return apiFetch<CreatedResponse>('/auth/register', { method: 'POST', body: form })
}
