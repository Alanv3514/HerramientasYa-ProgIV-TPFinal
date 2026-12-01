from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer

from api.middlewares.protected import protected
from api.model.herramientas import (
    CreateHerramientaRequest,
    CreateHerramientaResponse,
    UpdateHerramientaRequest,
)
from api.permisos import permission_check, usuario_habilitado
from dependencies import CurrentUserIdDep, HerramientaServiceDep
from model import permisos as P
from model.herramientas import Herramienta, HerramientaBase

router = APIRouter(tags=["Herramientas"])
# Publicar y editar exige rol PROPIETARIO y cuenta validada (RN-10, RNF-03).
propietario_habilitado = [
    Depends(HTTPBearer()),
    Depends(permission_check(P.PUBLICAR_HERRAMIENTAS)),
    Depends(usuario_habilitado),
]


@router.post(
    "/herramientas", response_model=CreateHerramientaResponse, status_code=201, dependencies=propietario_habilitado
)
@protected
def crear_herramienta(
    req: CreateHerramientaRequest, service: HerramientaServiceDep, me_id: CurrentUserIdDep
) -> Herramienta:
    base = HerramientaBase(**req.model_dump(exclude={"carreras"}))
    return service.crear(base, me_id, req.carreras)


@router.patch(
    "/herramientas/{herramienta_id}",
    response_model=CreateHerramientaResponse,
    dependencies=propietario_habilitado,
)
@protected
def editar_herramienta(
    herramienta_id: int,
    req: UpdateHerramientaRequest,
    service: HerramientaServiceDep,
    me_id: CurrentUserIdDep,
) -> Herramienta:
    herramienta = service.get_herramienta_by_id(herramienta_id)
    if not herramienta:
        raise HTTPException(status_code=404, detail="Herramienta no encontrada")
    base = HerramientaBase(**req.model_dump(exclude={"carreras", "estado"}))
    return service.editar(herramienta, base, req.carreras, req.estado, me_id)
