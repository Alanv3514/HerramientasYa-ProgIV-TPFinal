from fastapi import APIRouter

from api.middlewares.protected import protected
from api.model.carreras import GetCarreraResponse
from api.model.perfil import AgregarRol, EditarPerfil, PerfilResponse
from dependencies import CarreraRepositoryDep, CurrentUserDep, UsuarioRepositoryDep
from services.perfil import agregar_rol

router = APIRouter(tags=["Perfil"])


@router.get("/me")
@protected
def mi_perfil(usuario: CurrentUserDep, carreras: CarreraRepositoryDep) -> PerfilResponse:
    carrera = carreras.get_by_id(usuario.carrera_id)
    return PerfilResponse(
        **usuario.model_dump(exclude={"password_hash"}),
        carrera=GetCarreraResponse(id=carrera.id, nombre=carrera.nombre),
        roles=sorted(r.name for r in usuario.roles),
        permisos=sorted({p.name for r in usuario.roles for p in r.permissions}),
    )


@router.patch("/me", status_code=204)
@protected
def editar_perfil(datos: EditarPerfil, usuario: CurrentUserDep, repo: UsuarioRepositoryDep):
    repo.actualizar(usuario, datos.model_dump(exclude_unset=True))


@router.post("/me/roles", status_code=204)
@protected
def sumar_rol(datos: AgregarRol, usuario: CurrentUserDep, repo: UsuarioRepositoryDep):
    agregar_rol(usuario, datos.rol, repo)
