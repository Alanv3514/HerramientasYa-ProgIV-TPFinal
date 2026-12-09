from abc import ABC, abstractmethod
from datetime import UTC, datetime
from urllib.parse import urlencode

from config import get_settings
from dependencies import RestablecimientoRepositoryDep, UsuarioRepositoryDep
from model.restablecimientos import TokenRestablecimiento
from model.usuarios import EstadoUsuario, Usuario
from services.errores import CuentaNoHabilitadaError, ReglaDeNegocioError
from services.reglas_restablecimiento import (
    LINK_INVALIDO,
    VIGENCIA,
    esta_vigente,
    hash_token,
    nuevo_token,
    texto_del_email,
)
from utils.email import Email
from utils.hash import hash_password


class RestablecimientoServiceInterface(ABC):
    @abstractmethod
    def pedir(self, email: str) -> Email | None: ...

    @abstractmethod
    def restablecer(self, token: str, password: str) -> Usuario: ...


class RestablecimientoService(RestablecimientoServiceInterface):
    def __init__(self, repo: RestablecimientoRepositoryDep, usuarios: UsuarioRepositoryDep):
        self.repo = repo
        self.usuarios = usuarios

    def pedir(self, email: str) -> Email | None:
        """RF-25: arma el email con el link. None si no hay a quién mandarlo.

        El router responde lo mismo en los dos casos, para no revelar qué emails están registrados.
        """
        usuario = self.usuarios.get_by_email(email)
        # RF-02: un SUSPENDIDO no puede entrar, así que tampoco recibe el link.
        if usuario is None or usuario.estado == EstadoUsuario.SUSPENDIDO:
            return None
        token, token_hash = nuevo_token()
        ahora = datetime.now(UTC)
        self.repo.crear(TokenRestablecimiento(usuario_id=usuario.id, token_hash=token_hash, vence_en=ahora + VIGENCIA))
        link = f"{get_settings().web_url}/restablecer?{urlencode({'token': token})}"
        asunto = "Restablecer tu contraseña de Herramientas Ya"
        return Email(usuario.email, asunto, texto_del_email(usuario.nombre, link))

    def restablecer(self, token: str, password: str) -> Usuario:
        guardado = self.repo.get_by_hash(hash_token(token))
        ahora = datetime.now(UTC)
        if guardado is None or not esta_vigente(guardado.vence_en, guardado.usado_en, ahora):
            raise ReglaDeNegocioError(LINK_INVALIDO)
        usuario = self.usuarios.get_by_id(guardado.usuario_id)
        # Lo pueden haber suspendido después de mandarle el link (RF-02).
        if usuario.estado == EstadoUsuario.SUSPENDIDO:
            raise CuentaNoHabilitadaError("Tu cuenta está suspendida")
        if not self.repo.usar(guardado.id, usuario, hash_password(password), ahora):
            raise ReglaDeNegocioError(LINK_INVALIDO)  # otro pedido lo usó recién
        return usuario
