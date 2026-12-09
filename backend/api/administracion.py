from fastapi import APIRouter, Depends, Query
from fastapi.security import HTTPBearer

from api.middlewares.protected import protected
from api.model.administracion import EstadoRequest, GetUsuariosResponse
from api.model.carreras import GetCarreraResponse
from api.model.constancias import ConstanciaResumen
from api.permisos import permission_check, usuario_habilitado
from dependencies import AdministracionServiceDep, ConstanciaServiceDep, CurrentUserIdDep
from model import permisos as P
from model.usuarios import EstadoUsuario

router = APIRouter(tags=["Administración"], dependencies=[Depends(HTTPBearer()), Depends(usuario_habilitado)])
ver = [Depends(permission_check(P.VER_USUARIOS))]
validar = [Depends(permission_check(P.VALIDAR_USUARIOS))]


@router.get("/users", dependencies=ver, include_in_schema=False)
@router.get("/usuarios", dependencies=ver, response_model=list[GetUsuariosResponse])
@protected
def listar(
    servicio: AdministracionServiceDep,
    constancias: ConstanciaServiceDep,
    estado: EstadoUsuario | None = None,
    offset: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
) -> list[GetUsuariosResponse]:
    filas = servicio.listar(estado, offset, limit)
    # #130: la constancia de toda la página en una sola consulta, sin los archivos.
    resumenes = constancias.resumen_de([u.id for u, _ in filas])
    return [
        GetUsuariosResponse(
            **u.model_dump(),
            carrera=GetCarreraResponse(id=c.id, nombre=c.nombre),
            constancia=ConstanciaResumen.desde(resumenes.get(u.id)),
        )
        for u, c in filas
    ]


@router.patch("/users/{usuario_id}/estado", dependencies=validar, include_in_schema=False, status_code=204)
@router.patch("/usuarios/{usuario_id}/estado", dependencies=validar, status_code=204)
@protected
def cambiar_estado(usuario_id: int, datos: EstadoRequest, servicio: AdministracionServiceDep, me: CurrentUserIdDep):
    servicio.cambiar_estado(usuario_id, datos.estado, datos.motivo, me)
