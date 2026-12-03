from collections.abc import Sequence
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.security import HTTPBearer

from api.middlewares.protected import protected
from api.model.herramientas import (
    CreateHerramientaRequest,
    CreateHerramientaResponse,
    HerramientaCatalogoResponse,
    MiHerramientaResponse,
    UpdateHerramientaRequest,
)
from api.permisos import permission_check, usuario_habilitado
from dependencies import CurrentUserIdDep, HerramientaServiceDep, OptionalUserDep
from model import permisos as P
from model.herramientas import Herramienta, HerramientaBase

router = APIRouter(tags=["Herramientas"])
# Publicar y editar exige rol PROPIETARIO y cuenta validada (RN-10, RNF-03).
propietario_habilitado = [
    Depends(HTTPBearer()),
    Depends(permission_check(P.PUBLICAR_HERRAMIENTAS)),
    Depends(usuario_habilitado),
]


# Público (RF-12, RF-13): el catálogo que ve cualquiera.
@router.get("/herramientas", response_model=Sequence[HerramientaCatalogoResponse])
def get_catalogo(
    service: HerramientaServiceDep,
    q: str | None = None,
    categoria: int | None = None,
    carrera: int | None = None,
    precio_min: Annotated[Decimal | None, Query(alias="min")] = None,
    precio_max: Annotated[Decimal | None, Query(alias="max")] = None,
    offset: int = 0,
    limit: Annotated[int, Query(le=100)] = 20,
) -> Sequence[Herramienta]:
    return service.get_catalogo(
        q=q,
        categoria_id=categoria,
        carrera_id=carrera,
        precio_min=precio_min,
        precio_max=precio_max,
        offset=offset,
        limit=limit,
    )


# Público (RF-14): detalle. Si la publicación está oculta, solo la ve el dueño (RF-23).
@router.get("/herramientas/{herramienta_id}", response_model=HerramientaCatalogoResponse)
def get_detalle(
    herramienta_id: int, service: HerramientaServiceDep, usuario: OptionalUserDep
) -> Herramienta:
    return service.get_detalle(herramienta_id, usuario.id if usuario else None)


# RF-11: las propias, incluidas inactivas y ocultas. Paginado (RNF-07).
@router.get(
    "/me/herramientas",
    response_model=Sequence[MiHerramientaResponse],
    dependencies=propietario_habilitado,
)
@protected
def get_mis_herramientas(
    service: HerramientaServiceDep,
    me_id: CurrentUserIdDep,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> Sequence[Herramienta]:
    return service.get_mis_herramientas(me_id, offset=offset, limit=limit)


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
