from fastapi import APIRouter, Depends
from fastapi.security import HTTPBearer

from api.middlewares.protected import protected
from api.model.alquileres import AlquilerCreado, SolicitudAlquiler
from api.permisos import permission_check, usuario_habilitado
from dependencies import AlquilerServiceDep, CurrentUserIdDep
from model import permisos as P
from model.alquileres import Alquiler

router = APIRouter(prefix="/alquileres", tags=["Alquileres"], dependencies=[Depends(HTTPBearer())])
cliente_habilitado = [Depends(permission_check(P.SOLICITAR_ALQUILERES)), Depends(usuario_habilitado)]


@router.post("", response_model=AlquilerCreado, status_code=201, dependencies=cliente_habilitado)
@protected
def solicitar(datos: SolicitudAlquiler, servicio: AlquilerServiceDep, me: CurrentUserIdDep):
    return servicio.solicitar(datos.herramienta_id, datos.fecha_inicio, datos.fecha_fin, me)


@router.get("/{alquiler_id}", response_model=Alquiler)
@protected
def detalle(alquiler_id: int, servicio: AlquilerServiceDep, me: CurrentUserIdDep):
    return servicio.detalle(alquiler_id, me)
