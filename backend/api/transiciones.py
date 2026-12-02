from typing import Annotated

from fastapi import APIRouter, Depends

from api.middlewares.protected import protected
from api.permisos import permission_check, usuario_habilitado
from dependencies import CurrentUserIdDep
from model import permisos as P
from model.alquileres import EstadoAlquiler
from repositories.transiciones import TransicionRepository
from services.transiciones import cambiar_estado

router = APIRouter(prefix="/alquileres", tags=["Alquileres"])
RepoDep = Annotated[TransicionRepository, Depends(TransicionRepository)]
gestionar = [Depends(permission_check(P.GESTIONAR_SOLICITUDES)), Depends(usuario_habilitado)]
cancelacion = [Depends(permission_check(P.SOLICITAR_ALQUILERES)), Depends(usuario_habilitado)]


@router.post("/{alquiler_id}/confirmar", status_code=204, dependencies=gestionar)
@protected
def confirmar(alquiler_id: int, repo: RepoDep, me: CurrentUserIdDep):
    cambiar_estado(repo, alquiler_id, me, EstadoAlquiler.CONFIRMADO)


@router.post("/{alquiler_id}/rechazar", status_code=204, dependencies=gestionar)
@protected
def rechazar(alquiler_id: int, repo: RepoDep, me: CurrentUserIdDep):
    cambiar_estado(repo, alquiler_id, me, EstadoAlquiler.RECHAZADO)


@router.post("/{alquiler_id}/entregar", status_code=204, dependencies=gestionar)
@protected
def entregar(alquiler_id: int, repo: RepoDep, me: CurrentUserIdDep):
    cambiar_estado(repo, alquiler_id, me, EstadoAlquiler.EN_CURSO)


@router.post("/{alquiler_id}/cancelar", status_code=204, dependencies=cancelacion)
@protected
def cancelar(alquiler_id: int, repo: RepoDep, me: CurrentUserIdDep):
    cambiar_estado(repo, alquiler_id, me, EstadoAlquiler.CANCELADO)
