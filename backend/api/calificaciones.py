from fastapi import APIRouter, Depends
from fastapi.security import HTTPBearer

from api.middlewares.protected import protected
from api.model.calificaciones import (
    CreateCalificacionRequest,
    CreateCalificacionResponse,
    PromedioResponse,
    ReputacionResponse,
    ResenaResponse,
    UsuarioPublico,
)
from api.permisos import permission_check, usuario_habilitado
from dependencies import CalificacionServiceDep, CurrentUserIdDep
from model import permisos as P
from model.calificaciones import Calificacion, CalificacionBase

router = APIRouter(tags=["Calificaciones"])
puede_calificar = [Depends(HTTPBearer()), Depends(permission_check(P.CALIFICAR)), Depends(usuario_habilitado)]


@router.post(
    "/alquileres/{alquiler_id}/calificaciones",
    response_model=CreateCalificacionResponse,
    status_code=201,
    dependencies=puede_calificar,
)
@protected
def calificar(
    alquiler_id: int, req: CreateCalificacionRequest, service: CalificacionServiceDep, me_id: CurrentUserIdDep
) -> Calificacion:
    # Un comentario vacío es lo mismo que no comentar.
    base = CalificacionBase(puntaje=req.puntaje, comentario=req.comentario or None)
    return service.calificar(alquiler_id, me_id, base)


# Pública: el detalle de una herramienta muestra la reputación de su propietario (RF-14, RF-21).
@router.get("/usuarios/{usuario_id}/reputacion")
def get_reputacion(usuario_id: int, service: CalificacionServiceDep) -> ReputacionResponse:
    reputacion = service.reputacion(usuario_id)

    def promedio(rol: str) -> PromedioResponse:
        valor, cantidad = reputacion.promedios.get(rol, (None, 0))
        return PromedioResponse(promedio=valor, cantidad=cantidad)

    u = reputacion.usuario
    return ReputacionResponse(
        usuario=UsuarioPublico(id=u.id, nombre=u.nombre, apellido=u.apellido),
        como_propietario=promedio(P.PROPIETARIO),
        como_cliente=promedio(P.CLIENTE),
        resenas=[ResenaResponse(**c.model_dump(), autor=autor) for c, autor in reputacion.resenas],
    )
