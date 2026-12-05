from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass
from decimal import Decimal

from dependencies import HerramientaRepositoryDep, HistorialRepositoryDep
from model.alquileres import Alquiler
from services.errores import NoEncontradoError, NoEsDuenioError


@dataclass(frozen=True)
class Historial:
    total: Decimal  # ingresos del propietario o gastos del cliente
    cantidad: int
    alquileres: Sequence[tuple[Alquiler, str, int, str]]  # con la herramienta y la otra parte


class HistorialServiceInterface(ABC):
    @abstractmethod
    def de_usuario(self, usuario_id: int, como: str, offset: int, limit: int) -> Historial: ...

    @abstractmethod
    def de_herramienta(self, herramienta_id: int, usuario_id: int, offset: int, limit: int) -> Historial: ...


class HistorialService(HistorialServiceInterface):
    def __init__(self, repo: HistorialRepositoryDep, herramientas: HerramientaRepositoryDep):
        self.repo = repo
        self.herramientas = herramientas

    def _historial(self, por: str, titular_id: int, offset: int, limit: int) -> Historial:
        total, cantidad = self.repo.totales(por, titular_id)
        return Historial(total, cantidad, self.repo.fetch_finalizados(por, titular_id, offset, limit))

    def de_usuario(self, usuario_id: int, como: str, offset: int, limit: int) -> Historial:
        return self._historial(como, usuario_id, offset, limit)

    def de_herramienta(self, herramienta_id: int, usuario_id: int, offset: int, limit: int) -> Historial:
        herramienta = self.herramientas.get_by_id(herramienta_id)
        if herramienta is None:
            raise NoEncontradoError("Herramienta no encontrada")
        if herramienta.propietario_id != usuario_id:  # RNF-03
            raise NoEsDuenioError("Solo el propietario puede ver el historial de esta herramienta")
        return self._historial("herramienta", herramienta_id, offset, limit)
