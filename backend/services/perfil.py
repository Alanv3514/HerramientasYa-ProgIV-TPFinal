from model import permisos as P
from model.usuarios import Usuario
from repositories.usuarios import UsuarioRepository
from services.errores import ReglaDeNegocioError


def agregar_rol(usuario: Usuario, nombre: str, repo: UsuarioRepository) -> None:
    if nombre not in (P.CLIENTE, P.PROPIETARIO):
        raise ReglaDeNegocioError("Solo podés sumar el rol CLIENTE o PROPIETARIO")
    repo.agregar_rol(usuario, nombre)
