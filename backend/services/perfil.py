from abc import ABC, abstractmethod

from dependencies import CarreraRepositoryDep, UsuarioRepositoryDep
from model import permisos as P
from model.carreras import Carrera
from model.usuarios import Usuario
from services.errores import ReglaDeNegocioError
from utils.hash import hash_password, verify_password


class PerfilServiceInterface(ABC):
    @abstractmethod
    def carrera_del_usuario(self, usuario: Usuario) -> Carrera: ...

    @abstractmethod
    def actualizar(self, usuario: Usuario, cambios: dict[str, str]) -> None: ...

    @abstractmethod
    def agregar_rol(self, usuario: Usuario, nombre: str) -> None: ...

    @abstractmethod
    def cambiar_password(self, usuario: Usuario, actual: str, nueva: str) -> None: ...


class PerfilService(PerfilServiceInterface):
    def __init__(self, repo: UsuarioRepositoryDep, carreras: CarreraRepositoryDep):
        self.repo = repo
        self.carreras = carreras

    def carrera_del_usuario(self, usuario: Usuario) -> Carrera:
        return self.carreras.get_by_id(usuario.carrera_id)

    def actualizar(self, usuario: Usuario, cambios: dict[str, str]) -> None:
        self.repo.actualizar(usuario, cambios)

    def agregar_rol(self, usuario: Usuario, nombre: str) -> None:
        if nombre not in (P.CLIENTE, P.PROPIETARIO):
            raise ReglaDeNegocioError("Solo podés sumar el rol CLIENTE o PROPIETARIO")
        self.repo.agregar_rol(usuario, nombre)

    def cambiar_password(self, usuario: Usuario, actual: str, nueva: str) -> None:
        # #129: pide la actual, así un token robado o una sesión abierta no alcanza para cambiarla.
        if not verify_password(actual, usuario.password_hash):
            raise ReglaDeNegocioError("La contraseña actual no es correcta")
        self.repo.actualizar(usuario, {"password_hash": hash_password(nueva)})
