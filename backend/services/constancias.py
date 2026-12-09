from abc import ABC, abstractmethod
from datetime import UTC, datetime

from dependencies import ConstanciaRepositoryDep, UsuarioRepositoryDep
from model.constancias import Constancia
from model.usuarios import EstadoUsuario
from services.errores import NoEncontradoError, ReglaDeNegocioError
from services.reglas_constancias import nueva_constancia


class ConstanciaServiceInterface(ABC):
    @abstractmethod
    def obtener(self, usuario_id: int) -> Constancia: ...

    @abstractmethod
    def resumen_de(self, usuario_ids: list[int]) -> dict[int, tuple[datetime, str | None]]: ...

    @abstractmethod
    def reemplazar(self, usuario_id: int, datos: bytes) -> Constancia: ...

    @abstractmethod
    def pedir_otra(self, usuario_id: int, motivo: str) -> Constancia: ...


class ConstanciaService(ConstanciaServiceInterface):
    def __init__(self, repo: ConstanciaRepositoryDep, usuarios: UsuarioRepositoryDep):
        self.repo = repo
        self.usuarios = usuarios

    def _pendiente(self, usuario_id: int):
        usuario = self.usuarios.get_by_id(usuario_id)
        if usuario is None:
            raise NoEncontradoError("Usuario no encontrado")
        if usuario.estado != EstadoUsuario.PENDIENTE:
            raise ReglaDeNegocioError("La constancia solo se cambia mientras la cuenta espera la validación")
        return usuario

    def obtener(self, usuario_id: int) -> Constancia:
        constancia = self.repo.get_by_usuario(usuario_id)
        if constancia is None:
            raise NoEncontradoError("No hay una constancia cargada")
        return constancia

    def resumen_de(self, usuario_ids: list[int]) -> dict[int, tuple[datetime, str | None]]:
        return self.repo.resumen_de(usuario_ids)

    def reemplazar(self, usuario_id: int, datos: bytes) -> Constancia:
        # El usuario sube otra, por ejemplo después de que el ADMIN la rechazó.
        self._pendiente(usuario_id)
        nueva = nueva_constancia(usuario_id, datos)
        constancia = self.repo.get_by_usuario(usuario_id) or nueva
        constancia.archivo, constancia.tipo, constancia.datos = nueva.archivo, nueva.tipo, nueva.datos
        constancia.subida_en = datetime.now(UTC)
        constancia.motivo_rechazo = None  # vuelve a quedar para revisar
        return self.repo.guardar(constancia)

    def pedir_otra(self, usuario_id: int, motivo: str) -> Constancia:
        # RF-04: el ADMIN la rechaza con un motivo; la cuenta sigue PENDIENTE para que suba otra.
        self._pendiente(usuario_id)
        if not motivo.strip():
            raise ReglaDeNegocioError("Indicá por qué hace falta otra constancia")
        constancia = self.obtener(usuario_id)
        constancia.motivo_rechazo = motivo.strip()
        return self.repo.guardar(constancia)
