from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.security import HTTPBearer

from api.middlewares.protected import protected
from api.model.carreras import (
    CreateCarreraRequest,
    CreateCarreraResponse,
    DeleteCarreraResponse,
    GetCarreraResponse,
)
from api.permisos import permission_check
from dependencies import CarreraServiceDep
from model import permisos as P
from model.carreras import Carrera, CarreraBase

router = APIRouter(tags=["Carreras"])
# HTTPBearer muestra el candado en /docs. La escritura es solo del ADMIN (RF-24).
solo_admin = [Depends(HTTPBearer()), Depends(permission_check(P.GESTIONAR_CARRERAS))]


# Pública: el registro la usa antes de que exista una sesión (RF-01).
@router.get("/carreras", response_model=Sequence[GetCarreraResponse])
def get_carreras(
    service: CarreraServiceDep,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> Sequence[Carrera]:
    return service.get_carreras(offset, limit)


@router.post("/carreras", response_model=CreateCarreraResponse, status_code=201, dependencies=solo_admin)
@protected
def create_carrera(req: CreateCarreraRequest, service: CarreraServiceDep) -> Carrera:
    return service.create_carrera(CarreraBase(nombre=req.nombre))


@router.patch("/carreras/{carrera_id}", response_model=CreateCarreraResponse, dependencies=solo_admin)
@protected
def update_carrera(carrera_id: int, req: CreateCarreraRequest, service: CarreraServiceDep) -> Carrera:
    carrera = service.get_carrera_by_id(carrera_id)
    if not carrera:
        raise HTTPException(status_code=404, detail="Carrera no encontrada")
    return service.update_carrera(carrera, CarreraBase(nombre=req.nombre))


@router.delete("/carreras/{carrera_id}", response_model=DeleteCarreraResponse, dependencies=solo_admin)
@protected
def delete_carrera(carrera_id: int, service: CarreraServiceDep) -> DeleteCarreraResponse:
    carrera = service.get_carrera_by_id(carrera_id)
    if not carrera:
        raise HTTPException(status_code=404, detail="Carrera no encontrada")
    service.delete_carrera(carrera)
    return DeleteCarreraResponse(msg="Carrera borrada")
