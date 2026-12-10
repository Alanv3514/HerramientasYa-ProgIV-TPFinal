// De una herramienta del catálogo (GET /herramientas) a lo que muestra ToolCard.
// Lo comparten el catálogo (#29) y las publicaciones del perfil público (#144).
import { urlDeApi } from '../../api/client'
import type { HerramientaCatalogo } from '../../api/types'
import type { ToolCardData } from './ToolCard'

// El catálogo solo lista herramientas ACTIVA (RN-02): por eso el estado va fijo.
export function catalogoATarjeta(h: HerramientaCatalogo, conPropietario = true): ToolCardData {
  return {
    nombre: h.nombre,
    descripcion: h.descripcion,
    categoria: h.categoria.nombre,
    carreras: h.carreras.map((c) => c.nombre),
    conservacion: h.conservacion,
    precio_dia: h.precio_dia,
    deposito: h.deposito,
    estado: 'ACTIVA',
    foto: h.fotos[0] ? urlDeApi(h.fotos[0].url) : null, // RF-12: la primera foto
    // En el perfil de quien publica no se repite «Publicado por»: ya se sabe de quién es.
    propietario: conPropietario ? {
      id: h.propietario.id,
      nombre: `${h.propietario.nombre} ${h.propietario.apellido}`,
      reputacion: h.reputacion_propietario.promedio,
      calificaciones: h.reputacion_propietario.cantidad,
    } : undefined,
  }
}
