import { apiFetch } from './client'
import type { CreatedResponse, LoginResponse, RegistroRequest } from './types'

export const login = (email: string, password: string) =>
  apiFetch<LoginResponse>('/auth/login', { method: 'POST', body: { email, password } })

// RF-01: crea la cuenta en estado PENDIENTE. No inicia sesión.
export const registrar = (datos: RegistroRequest) =>
  apiFetch<CreatedResponse>('/auth/register', { method: 'POST', body: datos })
