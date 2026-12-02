from typing import Annotated

from fastapi import APIRouter, Depends

from api.middlewares.protected import protected
from api.model.alquileres import AlquilerCreado, SolicitudAlquiler
from api.permisos import permission_check, usuario_habilitado
from dependencies import CurrentUserIdDep
from model import permisos as P
from model.alquileres import Alquiler
from repositories.alquileres import AlquilerRepository
from services import alquileres as servicio

router = APIRouter(prefix="/alquileres", tags=["Alquileres"])
RepoDep = Annotated[AlquilerRepository, Depends(AlquilerRepository)]
cliente_habilitado = [Depends(permission_check(P.SOLICITAR_ALQUILERES)), Depends(usuario_habilitado)]


@router.post("", response_model=AlquilerCreado, status_code=201, dependencies=cliente_habilitado)
@protected
def solicitar(datos: SolicitudAlquiler, repo: RepoDep, me: CurrentUserIdDep):
    return servicio.solicitar(repo, datos.herramienta_id, datos.fecha_inicio, datos.fecha_fin, me)


@router.get("/{alquiler_id}", response_model=Alquiler)
@protected
def detalle(alquiler_id: int, repo: RepoDep, me: CurrentUserIdDep):
    return servicio.detalle(repo, alquiler_id, me)
