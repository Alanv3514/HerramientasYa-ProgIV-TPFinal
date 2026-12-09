from typing import Literal

from fastapi import APIRouter, Depends, Query
from fastapi.security import HTTPBearer

from api.middlewares.protected import protected
from api.model.alquileres import (
    CreateAlquilerRequest,
    CreateAlquilerResponse,
    GetAlquileresResponse,
    GetAlquilerResponse,
    ReferenciaResponse,
)
from api.model.calificaciones import PromedioResponse
from api.permisos import permission_check, usuario_habilitado
from dependencies import AlquilerServiceDep, CalificacionServiceDep, CurrentUserIdDep
from model import permisos as P
from model.alquileres import Alquiler, EstadoAlquiler

router = APIRouter(prefix="/alquileres", tags=["Alquileres"], dependencies=[Depends(HTTPBearer())])
cliente_habilitado = [Depends(permission_check(P.SOLICITAR_ALQUILERES)), Depends(usuario_habilitado)]


@router.post("", response_model=CreateAlquilerResponse, status_code=201, dependencies=cliente_habilitado)
@protected
def solicitar(datos: CreateAlquilerRequest, servicio: AlquilerServiceDep, me: CurrentUserIdDep):
    return servicio.solicitar(datos.herramienta_id, datos.fecha_inicio, datos.fecha_fin, me)


@router.get("/{alquiler_id}", response_model=GetAlquilerResponse)
@protected
def detalle(alquiler_id: int, servicio: AlquilerServiceDep, me: CurrentUserIdDep) -> Alquiler:
    return servicio.detalle(alquiler_id, me)


@router.get("", response_model=list[GetAlquileresResponse])
@protected
def listar(
    servicio: AlquilerServiceDep,
    calificaciones: CalificacionServiceDep,
    me: CurrentUserIdDep,
    como: Literal["cliente", "propietario"],
    estado: EstadoAlquiler | None = None,
    offset: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
):
    filas = servicio.listar_propios(me, como, estado, offset, limit)
    # #37: la reputación de la otra parte en el rol que cumple: al propietario le importa el cliente como cliente.
    rol = P.CLIENTE if como == "propietario" else P.PROPIETARIO
    reputaciones = calificaciones.promedios_de({fila[2] for fila in filas}, rol)
    return [
        GetAlquileresResponse(
            **a.model_dump(),
            herramienta=ReferenciaResponse(id=a.herramienta_id, nombre=h),
            otra_parte=ReferenciaResponse(id=parte_id, nombre=nombre),
            calificado=calificado,
            reputacion_otra_parte=PromedioResponse.desde(reputaciones.get(parte_id)),
        )
        for a, h, parte_id, nombre, calificado in filas
    ]
