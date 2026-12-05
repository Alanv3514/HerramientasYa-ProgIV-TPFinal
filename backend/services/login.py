from abc import ABC, abstractmethod

from dependencies import UsuarioRepositoryDep
from model.usuarios import EstadoUsuario, Usuario
from services.errores import CuentaNoHabilitadaError
from utils.hash import verify_password


class LoginServiceInterface(ABC):
    @abstractmethod
    def login(self, email: str, pwd: str) -> Usuario | None: ...


class LoginService(LoginServiceInterface):
    def __init__(self, repo: UsuarioRepositoryDep):
        self.repo = repo

    def login(self, email: str, pwd: str) -> Usuario | None:
        usuario = self.repo.get_by_email(email)
        if not usuario or not verify_password(pwd, usuario.password_hash):
            return None
        if usuario.estado == EstadoUsuario.SUSPENDIDO:  # RF-02
            raise CuentaNoHabilitadaError("Tu cuenta está suspendida")
        return usuario
