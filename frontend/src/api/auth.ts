import { apiFetch } from './client'
import type { CreatedResponse, LoginResponse, MensajeResponse, RegistroRequest } from './types'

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

// #129 (RF-25): la respuesta es la misma exista o no la cuenta.
export const pedirRestablecimiento = (email: string) =>
  apiFetch<MensajeResponse>('/auth/password/olvido', { method: 'POST', body: { email } })

// Con el token del link del email. Devuelve un JWT: se entra directo.
export const restablecerPassword = (token: string, password: string) =>
  apiFetch<LoginResponse>('/auth/password/restablecer', { method: 'POST', body: { token, password } })

export const cambiarPassword = (actual: string, nueva: string) =>
  apiFetch<void>('/me/password', { method: 'PUT', body: { actual, nueva } })
