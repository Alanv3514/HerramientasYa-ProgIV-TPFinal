// Tipos de la API, copiados de backend/api/model/. Cada tarjeta suma los de sus endpoints,
// con un comentario que diga de qué endpoint salen. Los montos llegan como string ("1500.00")
// porque en el backend son Decimal.

// GET /health
export interface HealthResponse {
  status: string
}

// Respuesta de los POST y PATCH que crean o modifican un recurso.
export interface CreatedResponse {
  id: number
}

// POST /auth/login
export interface LoginResponse {
  msg: string
  token: string
}

export type EstadoUsuario = 'PENDIENTE' | 'VALIDADO' | 'SUSPENDIDO'

// GET /carreras
export interface Carrera {
  id: number
  nombre: string
}

// GET /me (#13). Forma acordada en el issue #13: la sesión se arma con este único pedido.
export interface Me {
  id: number
  nombre: string
  apellido: string
  email: string
  telefono: string
  legajo: string
  estado: EstadoUsuario
  carrera: Carrera
  roles: string[]
  permisos: string[]
}

// Roles que se eligen al registrarse (RF-01). ADMIN no se elige: lo asigna otro admin.
export type RolElegible = 'CLIENTE' | 'PROPIETARIO'

// POST /auth/register (#12). Responde 201 con CreatedResponse; el usuario queda PENDIENTE.
export interface RegistroRequest {
  nombre: string
  apellido: string
  email: string
  password: string
  telefono: string
  carrera_id: number
  legajo: string
  roles: RolElegible[]
}
