from fastapi import APIRouter, Depends
from fastapi.security import HTTPBearer

from api.middlewares.protected import protected
from api.model.alquileres import DevolucionResponse
from api.permisos import permission_check, usuario_habilitado
from dependencies import CurrentUserIdDep, TransicionServiceDep
from model import permisos as P
from model.alquileres import EstadoAlquiler

router = APIRouter(prefix="/alquileres", tags=["Alquileres"], dependencies=[Depends(HTTPBearer())])
gestionar = [Depends(permission_check(P.GESTIONAR_SOLICITUDES)), Depends(usuario_habilitado)]
cancelacion = [Depends(permission_check(P.SOLICITAR_ALQUILERES)), Depends(usuario_habilitado)]


@router.post("/{alquiler_id}/confirmar", status_code=204, dependencies=gestionar)
@protected
def confirmar(alquiler_id: int, servicio: TransicionServiceDep, me: CurrentUserIdDep):
    servicio.cambiar_estado(alquiler_id, me, EstadoAlquiler.CONFIRMADO)


@router.post("/{alquiler_id}/rechazar", status_code=204, dependencies=gestionar)
@protected
def rechazar(alquiler_id: int, servicio: TransicionServiceDep, me: CurrentUserIdDep):
    servicio.cambiar_estado(alquiler_id, me, EstadoAlquiler.RECHAZADO)


@router.post("/{alquiler_id}/entregar", status_code=204, dependencies=gestionar)
@protected
def entregar(alquiler_id: int, servicio: TransicionServiceDep, me: CurrentUserIdDep):
    servicio.cambiar_estado(alquiler_id, me, EstadoAlquiler.EN_CURSO)


@router.post("/{alquiler_id}/cancelar", status_code=204, dependencies=cancelacion)
@protected
def cancelar(alquiler_id: int, servicio: TransicionServiceDep, me: CurrentUserIdDep):
    servicio.cambiar_estado(alquiler_id, me, EstadoAlquiler.CANCELADO)


@router.post("/{alquiler_id}/devolver", response_model=DevolucionResponse, dependencies=gestionar)
@protected
def devolver(alquiler_id: int, servicio: TransicionServiceDep, me: CurrentUserIdDep):
    return servicio.devolver(alquiler_id, me)
