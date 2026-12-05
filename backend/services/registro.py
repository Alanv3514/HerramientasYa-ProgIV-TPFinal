from abc import ABC, abstractmethod

from dependencies import RegistroRepositoryDep
from model.usuarios import Usuario, UsuarioBase
from services.errores import ConflictoError, ReglaDeNegocioError
from utils.hash import hash_password


class RegistroServiceInterface(ABC):
    @abstractmethod
    def registrar(self, base: UsuarioBase, password: str, roles: set[str]) -> Usuario: ...


class RegistroService(RegistroServiceInterface):
    def __init__(self, repo: RegistroRepositoryDep):
        self.repo = repo

    def registrar(self, base: UsuarioBase, password: str, roles: set[str]) -> Usuario:
        if not self.repo.existe_carrera(base.carrera_id):
            raise ReglaDeNegocioError("La carrera elegida no existe")
        elegidos = self.repo.roles_por_nombre(roles)
        if len(elegidos) != len(roles):
            raise ReglaDeNegocioError("El rol elegido no está disponible")
        usuario = Usuario(**base.model_dump(), password_hash=hash_password(password))
        usuario.roles = elegidos
        creado = self.repo.create_usuario(usuario)
        if creado is None:
            raise ConflictoError("El email ya está registrado")
        return creado
