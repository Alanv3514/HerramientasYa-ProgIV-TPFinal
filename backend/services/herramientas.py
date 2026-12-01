from abc import ABC, abstractmethod
from collections.abc import Sequence

from dependencies import CarreraRepositoryDep, CategoriaRepositoryDep, HerramientaRepositoryDep
from model.carreras import Carrera
from model.herramientas import EstadoHerramienta, Herramienta, HerramientaBase
from services.errores import NoEncontradoError, NoEsDuenioError


class HerramientaServiceInterface(ABC):
    @abstractmethod
    def get_herramienta_by_id(self, herramienta_id: int) -> Herramienta | None: ...

    @abstractmethod
    def crear(
        self, base: HerramientaBase, propietario_id: int, carreras_ids: Sequence[int]
    ) -> Herramienta: ...

    @abstractmethod
    def editar(
        self,
        herramienta: Herramienta,
        base: HerramientaBase,
        carreras_ids: Sequence[int],
        estado: EstadoHerramienta | None,
        usuario_id: int,
    ) -> Herramienta: ...


class HerramientaService(HerramientaServiceInterface):
    def __init__(
        self,
        repo: HerramientaRepositoryDep,
        categorias: CategoriaRepositoryDep,
        carreras: CarreraRepositoryDep,
    ):
        self.repo = repo
        self.categorias = categorias
        self.carreras = carreras

    def get_herramienta_by_id(self, herramienta_id: int) -> Herramienta | None:
        return self.repo.get_by_id(herramienta_id)

    def _validar_categoria(self, categoria_id: int) -> None:
        if self.categorias.get_by_id(categoria_id) is None:
            raise NoEncontradoError("La categoría indicada no existe")

    def _validar_carreras(self, carreras_ids: Sequence[int]) -> list[Carrera]:
        carreras = [self.carreras.get_by_id(carrera_id) for carrera_id in carreras_ids]
        if any(carrera is None for carrera in carreras):
            raise NoEncontradoError("Alguna de las carreras indicadas no existe")
        return [carrera for carrera in carreras if carrera is not None]

    def crear(self, base: HerramientaBase, propietario_id: int, carreras_ids: Sequence[int]) -> Herramienta:
        self._validar_categoria(base.categoria_id)
        carreras = self._validar_carreras(carreras_ids)
        return self.repo.create_herramienta(base, propietario_id, carreras)

    def editar(
        self,
        herramienta: Herramienta,
        base: HerramientaBase,
        carreras_ids: Sequence[int],
        estado: EstadoHerramienta | None,
        usuario_id: int,
    ) -> Herramienta:
        # RNF-03: el permiso dice "podés publicar", no "esta herramienta es tuya".
        if herramienta.propietario_id != usuario_id:
            raise NoEsDuenioError("Solo el propietario puede editar esta herramienta")
        self._validar_categoria(base.categoria_id)
        carreras = self._validar_carreras(carreras_ids)
        return self.repo.update_herramienta(herramienta, base, carreras, estado)
