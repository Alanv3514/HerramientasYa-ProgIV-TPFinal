from abc import ABC, abstractmethod
from collections.abc import Sequence

from dependencies import HerramientaRepositoryDep
from model.herramientas import Herramienta
from services.errores import NoEncontradoError, ReglaDeNegocioError


def motivo_de_moderacion(oculta: bool, motivo: str | None) -> str | None:
    """RF-23: para ocultar hay que decir por qué. Al volver a mostrarla, el motivo se borra."""
    if not oculta:
        return None
    if not motivo:
        raise ReglaDeNegocioError("Indicá el motivo para ocultar la publicación")
    return motivo


class ModeracionServiceInterface(ABC):
    @abstractmethod
    def listar(self, oculta: bool | None, q: str | None, offset: int, limit: int) -> Sequence[Herramienta]: ...

    @abstractmethod
    def moderar(self, herramienta_id: int, oculta: bool, motivo: str | None) -> Herramienta: ...


class ModeracionService(ModeracionServiceInterface):
    def __init__(self, repo: HerramientaRepositoryDep):
        self.repo = repo

    def listar(self, oculta: bool | None, q: str | None, offset: int, limit: int) -> Sequence[Herramienta]:
        return self.repo.fetch_para_moderar(oculta, q, offset, limit)

    def moderar(self, herramienta_id: int, oculta: bool, motivo: str | None) -> Herramienta:
        herramienta = self.repo.get_by_id(herramienta_id)
        if herramienta is None:
            raise NoEncontradoError("Herramienta no encontrada")
        return self.repo.update_moderacion(herramienta, oculta, motivo_de_moderacion(oculta, motivo))
