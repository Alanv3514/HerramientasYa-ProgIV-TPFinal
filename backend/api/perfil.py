from fastapi import APIRouter, Depends
from fastapi.security import HTTPBearer

from api.middlewares.protected import protected
from api.model.carreras import GetCarreraResponse
from api.model.constancias import ConstanciaResumen
from api.model.perfil import AgregarRolRequest, EditarPerfilRequest, PerfilResponse
from dependencies import ConstanciaServiceDep, CurrentUserDep, PerfilServiceDep

# Todas las rutas de /me son privadas. HTTPBearer muestra el candado en /docs para probarlas con el token.
router = APIRouter(tags=["Perfil"], dependencies=[Depends(HTTPBearer())])


@router.get("/me")
@protected
def mi_perfil(usuario: CurrentUserDep, servicio: PerfilServiceDep, constancias: ConstanciaServiceDep) -> PerfilResponse:
    carrera = servicio.carrera_del_usuario(usuario)
    return PerfilResponse(
        **usuario.model_dump(exclude={"password_hash"}),
        carrera=GetCarreraResponse(id=carrera.id, nombre=carrera.nombre),
        roles=sorted(r.name for r in usuario.roles),
        permisos=sorted({p.name for r in usuario.roles for p in r.permissions}),
        constancia=ConstanciaResumen.desde(constancias.resumen_de([usuario.id]).get(usuario.id)),
    )


@router.patch("/me", status_code=204)
@protected
def editar_perfil(datos: EditarPerfilRequest, usuario: CurrentUserDep, servicio: PerfilServiceDep):
    servicio.actualizar(usuario, datos.model_dump(exclude_unset=True))


@router.post("/me/roles", status_code=204)
@protected
def sumar_rol(datos: AgregarRolRequest, usuario: CurrentUserDep, servicio: PerfilServiceDep):
    servicio.agregar_rol(usuario, datos.rol)
