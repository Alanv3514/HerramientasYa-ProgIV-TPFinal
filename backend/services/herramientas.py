from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from dependencies import (
    AlquilerRepositoryDep,
    CarreraRepositoryDep,
    CategoriaRepositoryDep,
    HerramientaRepositoryDep,
)
from model.alquileres import Alquiler
from model.carreras import Carrera
from model.herramientas import EstadoHerramienta, Herramienta, HerramientaBase
from repositories.herramientas import FiltrosCatalogo
from services.errores import NoEncontradoError, NoEsDuenioError, ReglaDeNegocioError
from services.reglas_fotos import fotos_para_publicar
from utils.fechas import fecha_de_hoy

# RN-11: pasar a estos estados exige que la herramienta no tenga alquileres activos.
ESTADOS_SIN_ALQUILER_ACTIVO = (EstadoHerramienta.INACTIVA, EstadoHerramienta.FUERA_DE_SERVICIO)


@dataclass(frozen=True)
class RangoFechas:
    desde: date
    hasta: date


@dataclass(frozen=True)
class DetalleHerramienta:
    herramienta: Herramienta
    ocupados: Sequence[Alquiler]


@dataclass(frozen=True)
class PaginaCatalogo:
    herramientas: Sequence[Herramienta]
    total: int  # todas las que cumplen los filtros, no solo las de esta página


@dataclass(frozen=True)
class HerramientaConPendientes:
    herramienta: Herramienta
    solicitudes_pendientes: int


class HerramientaServiceInterface(ABC):
    @abstractmethod
    def get_herramienta_by_id(self, herramienta_id: int) -> Herramienta | None: ...

    @abstractmethod
    def get_catalogo(
        self,
        *,
        q: str | None = None,
        categoria_id: int | None = None,
        carrera_id: int | None = None,
        propietario_id: int | None = None,
        precio_min: Decimal | None = None,
        precio_max: Decimal | None = None,
        rango: RangoFechas | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> PaginaCatalogo: ...

    @abstractmethod
    def get_detalle(self, herramienta_id: int, usuario_id: int | None = None) -> DetalleHerramienta: ...

    @abstractmethod
    def get_mis_herramientas(
        self, propietario_id: int, *, offset: int = 0, limit: int = 20
    ) -> Sequence[HerramientaConPendientes]: ...

    @abstractmethod
    def crear(
        self, base: HerramientaBase, propietario_id: int, carreras_ids: Sequence[int], fotos: Sequence[bytes]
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
        alquileres: AlquilerRepositoryDep,
    ):
        self.repo = repo
        self.categorias = categorias
        self.carreras = carreras
        self.alquileres = alquileres

    def get_herramienta_by_id(self, herramienta_id: int) -> Herramienta | None:
        return self.repo.get_by_id(herramienta_id)

    def get_catalogo(
        self,
        *,
        q: str | None = None,
        categoria_id: int | None = None,
        carrera_id: int | None = None,
        propietario_id: int | None = None,
        precio_min: Decimal | None = None,
        precio_max: Decimal | None = None,
        rango: RangoFechas | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> PaginaCatalogo:
        filtros = FiltrosCatalogo(
            q=q,
            categoria_id=categoria_id,
            carrera_id=carrera_id,
            propietario_id=propietario_id,
            precio_min=precio_min,
            precio_max=precio_max,
            desde=rango.desde if rango else None,
            hasta=rango.hasta if rango else None,
        )
        # El total no depende de offset ni limit: es para mostrar «N resultados» y las páginas.
        return PaginaCatalogo(
            self.repo.get_catalogo(filtros, offset=offset, limit=limit), self.repo.contar_catalogo(filtros)
        )

    def get_detalle(self, herramienta_id: int, usuario_id: int | None = None) -> DetalleHerramienta:
        herramienta = self.repo.get_by_id(herramienta_id)
        if herramienta is None:
            raise NoEncontradoError("Herramienta no encontrada")
        # RF-23/RNF-03: una publicación oculta no se revela; solo la ve su dueño.
        if herramienta.oculta and herramienta.propietario_id != usuario_id:
            raise NoEncontradoError("Herramienta no encontrada")
        # RF-14: calendario de fechas ocupadas desde hoy (RN-04).
        ocupados = self.alquileres.ocupados_desde(herramienta_id, fecha_de_hoy())
        return DetalleHerramienta(herramienta, ocupados)

    def get_mis_herramientas(
        self, propietario_id: int, *, offset: int = 0, limit: int = 20
    ) -> Sequence[HerramientaConPendientes]:
        # RF-11: cada herramienta con la cantidad de solicitudes pendientes.
        herramientas = self.repo.get_by_propietario(propietario_id, offset=offset, limit=limit)
        pendientes = self.alquileres.pendientes_por_herramienta(propietario_id)
        return [
            HerramientaConPendientes(herramienta, pendientes.get(herramienta.id, 0))
            for herramienta in herramientas
        ]

    def _validar_categoria(self, categoria_id: int) -> None:
        if self.categorias.get_by_id(categoria_id) is None:
            raise NoEncontradoError("La categoría indicada no existe")

    def _validar_carreras(self, carreras_ids: Sequence[int]) -> list[Carrera]:
        carreras = [self.carreras.get_by_id(carrera_id) for carrera_id in carreras_ids]
        if any(carrera is None for carrera in carreras):
            raise NoEncontradoError("Alguna de las carreras indicadas no existe")
        return [carrera for carrera in carreras if carrera is not None]

    def crear(
        self, base: HerramientaBase, propietario_id: int, carreras_ids: Sequence[int], fotos: Sequence[bytes]
    ) -> Herramienta:
        self._validar_categoria(base.categoria_id)
        carreras = self._validar_carreras(carreras_ids)
        # #143: se publica con sus fotos. Se validan todas antes de guardar: si una falla, no se crea nada.
        return self.repo.create_herramienta(base, propietario_id, carreras, fotos_para_publicar(fotos))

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
        # RN-11: no se pausa ni se saca de servicio una herramienta con alquileres activos.
        if (
            estado is not None
            and estado != herramienta.estado
            and estado in ESTADOS_SIN_ALQUILER_ACTIVO
            and self.alquileres.tiene_activos(herramienta.id)
        ):
            raise ReglaDeNegocioError(
                "No podés pausar ni sacar de servicio una herramienta con alquileres confirmados o en curso"
            )
        return self.repo.update_herramienta(herramienta, base, carreras, estado)
