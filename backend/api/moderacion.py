from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from fastapi.security import HTTPBearer

from api.middlewares.protected import protected
from api.model.moderacion import HerramientaModeradaResponse, ModeracionRequest
from api.permisos import permission_check
from dependencies import ModeracionServiceDep
from model import permisos as P
from model.herramientas import Herramienta

# RF-23: solo el ADMIN modera.
router = APIRouter(
    tags=["Moderación"],
    dependencies=[Depends(HTTPBearer()), Depends(permission_check(P.MODERAR_HERRAMIENTAS))],
)


# Todas las publicaciones, también las ocultas, para encontrarlas y volver a mostrarlas.
@router.get("/moderacion/herramientas", response_model=Sequence[HerramientaModeradaResponse])
@protected
def listar(
    service: ModeracionServiceDep,
    oculta: bool | None = None,
    q: str | None = None,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> Sequence[Herramienta]:
    return service.listar(oculta, q, offset, limit)


@router.patch("/herramientas/{herramienta_id}/moderacion", response_model=HerramientaModeradaResponse)
@protected
def moderar(herramienta_id: int, req: ModeracionRequest, service: ModeracionServiceDep) -> Herramienta:
    return service.moderar(herramienta_id, req.oculta, req.motivo)
