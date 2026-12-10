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

export interface MensajeResponse {
  msg: string
}

export type EstadoUsuario = 'PENDIENTE' | 'VALIDADO' | 'SUSPENDIDO'

// GET /carreras
export interface Carrera {
  id: number
  nombre: string
}

// GET /me (#13). Forma acordada en el issue #13: la sesión se arma con este único pedido.
// #130: la constancia sin el archivo. motivo_rechazo: el ADMIN pidió otra.
export interface ConstanciaResumen {
  subida_en: string
  motivo_rechazo: string | null
}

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
  constancia: ConstanciaResumen | null
}

// PATCH /me (RF-03): solo estos tres datos se editan. Responde 204.
export interface PerfilRequest {
  nombre: string
  apellido: string
  telefono: string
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

// GET /categorias
export interface Categoria {
  id: number
  nombre: string
  descripcion: string | null
}

// Estado de conservación de una herramienta (backend/model/herramientas.py).
export type Conservacion = 'NUEVA' | 'MUY_BUENA' | 'BUENA' | 'CON_DETALLES'

// Una foto de una herramienta (RF-08). La url es relativa a la API: se completa con urlDeApi.
export interface Foto {
  id: number
  url: string
}

// Promedio y cantidad de calificaciones en un rol (RF-21). promedio es null si todavía no tiene.
export interface Promedio {
  promedio: number | null
  cantidad: number
}

// GET /usuarios/{id}/reputacion (RF-21): pública, con las últimas 5 reseñas de cualquier rol.
export interface Resena {
  puntaje: number
  comentario: string | null
  fecha: string
  rol_calificado: 'PROPIETARIO' | 'CLIENTE'
  autor: string // solo el nombre
}

export interface Reputacion {
  usuario: { id: number; nombre: string; apellido: string } // #36: sin email ni teléfono
  como_propietario: Promedio
  como_cliente: Promedio
  resenas: Resena[]
}

// GET /herramientas (RF-12). El propietario llega sin email ni teléfono.
export interface HerramientaCatalogo {
  id: number
  nombre: string
  descripcion: string
  materias: string | null
  conservacion: Conservacion
  precio_dia: string
  deposito: string
  categoria: { id: number; nombre: string }
  carreras: Carrera[]
  propietario: { id: number; nombre: string; apellido: string }
  fotos: Foto[] // en orden: la primera es la de portada
  reputacion_propietario: Promedio // #37
}

// GET /herramientas/{id} (RF-14): un rango ocupado por un alquiler activo, desde hoy. Fechas "aaaa-mm-dd".
export interface RangoOcupado {
  fecha_inicio: string
  fecha_fin: string
}

// GET /herramientas/{id} (RF-14): lo mismo que el catálogo, más las fechas ocupadas.
export interface HerramientaDetalle extends HerramientaCatalogo {
  ocupados: RangoOcupado[]
}

// Estado de una herramienta (RF-09, backend/model/herramientas.py). INACTIVA es la baja lógica (RF-10).
export type EstadoHerramienta = 'ACTIVA' | 'INACTIVA' | 'FUERA_DE_SERVICIO'

// GET /me/herramientas (RF-11): lo que ve el dueño, con estado, moderación y solicitudes pendientes.
export interface MiHerramienta {
  id: number
  nombre: string
  descripcion: string
  materias: string | null
  conservacion: Conservacion
  precio_dia: string
  deposito: string
  estado: EstadoHerramienta
  oculta: boolean
  motivo_oculta: string | null
  categoria: { id: number; nombre: string }
  carreras: Carrera[]
  fotos: Foto[]
  solicitudes_pendientes: number
}

// POST /herramientas (RF-07) y PATCH /herramientas/{id} (RF-09). Los montos van como string
// ("1500.00"): el backend los valida como Decimal. El PATCH pide el cuerpo completo, más el estado.
export interface HerramientaRequest {
  nombre: string
  descripcion: string
  materias: string | null
  conservacion: Conservacion
  precio_dia: string
  deposito: string
  categoria_id: number
  carreras: number[] // al menos una (RF-07)
  estado?: EstadoHerramienta
}

// Filtros del catálogo (RF-13), tal como quedan en la URL: todos texto, vacío = sin filtro.
// desde y hasta van juntos (aaaa-mm-dd): si falta uno, la API responde 422.
export interface CatalogoFiltros {
  q?: string
  categoria?: string
  carrera?: string
  propietario?: string // #144: id de quien publica, para su perfil público
  min?: string
  max?: string
  desde?: string
  hasta?: string
}

// Estado de un alquiler (RF-16, backend/model/alquileres.py).
export type EstadoAlquiler = 'SOLICITADO' | 'CONFIRMADO' | 'EN_CURSO' | 'FINALIZADO' | 'RECHAZADO' | 'CANCELADO'

// GET /alquileres?como=cliente|propietario. otra_parte es el cliente o el propietario, según quién mira.
export interface AlquilerListado {
  id: number
  estado: EstadoAlquiler
  fecha_inicio: string
  fecha_fin: string
  dias: number
  costo: string
  deposito: string
  herramienta: { id: number; nombre: string }
  otra_parte: { id: number; nombre: string }
  calificado: boolean // si quien mira ya calificó a la otra parte (RN-09)
  reputacion_otra_parte: Promedio // #37: el cliente como cliente, o el propietario como propietario
}

// GET /alquileres/{id}. Lo de la devolución llega en null hasta que el alquiler está FINALIZADO (RF-18).
export interface AlquilerDetalle {
  id: number
  estado: EstadoAlquiler
  fecha_inicio: string
  fecha_fin: string
  dias: number
  precio_dia: string
  costo: string
  deposito: string
  fecha_devolucion: string | null
  dias_atraso: number | null
  recargo: string | null
  deposito_devuelto: string | null
  deuda: string | null
}

// GET /usuarios (RF-04, RF-05): lo que ve el ADMIN para validar, suspender o reactivar.
export interface UsuarioListado {
  id: number
  nombre: string
  apellido: string
  email: string
  legajo: string
  estado: EstadoUsuario
  carrera: Carrera
  constancia: ConstanciaResumen | null
}

// GET /moderacion/herramientas y PATCH /herramientas/{id}/moderacion (RF-23).
export interface HerramientaModerada {
  id: number
  nombre: string
  estado: EstadoHerramienta
  oculta: boolean
  motivo_oculta: string | null
  categoria: { id: number; nombre: string }
  propietario: { id: number; nombre: string; apellido: string }
}

// GET /me/historial?como= (RF-22): los alquileres FINALIZADOS. total y cantidad son de todos, no de la página.
export interface AlquilerFinalizado {
  id: number
  fecha_inicio: string
  fecha_fin: string
  fecha_devolucion: string
  dias: number
  costo: string
  recargo: string
  herramienta: { id: number; nombre: string }
  otra_parte: { id: number; nombre: string }
}

export interface Historial {
  total: string // costo más recargo, sin el depósito
  cantidad: number
  alquileres: AlquilerFinalizado[]
}
