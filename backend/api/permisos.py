from fastapi import HTTPException

from dependencies import CurrentUserDep
from model.usuarios import EstadoUsuario


def permission_check(permiso: str):
    def check(usuario: CurrentUserDep):
        if not any(p.name == permiso for rol in usuario.roles for p in rol.permissions):
            raise HTTPException(403, "No tenés permiso para esta acción")

    return check


def usuario_habilitado(usuario: CurrentUserDep):
    if usuario.estado != EstadoUsuario.VALIDADO:
        raise HTTPException(403, "Tu cuenta no está habilitada para esta acción")
