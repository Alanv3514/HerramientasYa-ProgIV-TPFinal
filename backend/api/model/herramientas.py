# Nivel de API: lo que viaja por HTTP
from collections.abc import Sequence
from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from api.model.calificaciones import PromedioResponse
from model.alquileres import Alquiler
from model.herramientas import Conservacion, EstadoHerramienta, Herramienta


class CreateHerramientaRequest(BaseModel):
    nombre: Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=120)]
    descripcion: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]
    materias: str | None = None
    conservacion: Conservacion
    # 422 si el precio no es positivo o el depósito es negativo.
    precio_dia: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    deposito: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    categoria_id: int
    # RF-07: una o más carreras en las que se usa.
    carreras: list[int] = Field(min_length=1)


class UpdateHerramientaRequest(CreateHerramientaRequest):
    # RF-09 y RF-10: la baja es pasar a INACTIVA; no existe DELETE.
    estado: EstadoHerramienta | None = None


class CreateHerramientaResponse(BaseModel):
    id: int


# RF-08: una foto, con la dirección desde la que se ve. Los bytes nunca viajan en el listado.
class FotoResponse(BaseModel):
    id: int
    url: str

    @model_validator(mode="before")
    @classmethod
    def desde_foto(cls, foto):
        if isinstance(foto, dict):
            return foto
        return {"id": foto.id, "url": f"/fotos/{foto.archivo}"}


# RF-12: datos públicos del catálogo. El propietario va sin email ni teléfono.
class CategoriaResumen(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str


class CarreraResumen(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str


class PropietarioResumen(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    apellido: str


# Lo público de una herramienta, tal como sale de la base. El catálogo y el detalle le suman lo calculado.
class HerramientaPublica(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    descripcion: str
    materias: str | None
    conservacion: Conservacion
    precio_dia: Decimal
    deposito: Decimal
    categoria: CategoriaResumen
    carreras: list[CarreraResumen]
    propietario: PropietarioResumen
    fotos: list[FotoResponse]  # en orden: la primera es la de portada


class HerramientaCatalogoResponse(HerramientaPublica):
    reputacion_propietario: PromedioResponse  # #37: como propietario, para decidir a quién alquilarle

    @classmethod
    def desde(cls, herramienta: Herramienta, reputacion: PromedioResponse) -> "HerramientaCatalogoResponse":
        return cls(**HerramientaPublica.model_validate(herramienta).model_dump(), reputacion_propietario=reputacion)


# RF-14: un rango de fechas ocupado por un alquiler activo.
class RangoOcupado(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    fecha_inicio: date
    fecha_fin: date


class HerramientaDetalleResponse(HerramientaCatalogoResponse):
    ocupados: list[RangoOcupado]

    @classmethod
    def desde(
        cls, herramienta: Herramienta, ocupados: Sequence[Alquiler], reputacion: PromedioResponse
    ) -> "HerramientaDetalleResponse":
        base = HerramientaPublica.model_validate(herramienta)
        return cls(
            **base.model_dump(),
            reputacion_propietario=reputacion,
            ocupados=[RangoOcupado.model_validate(ocupado) for ocupado in ocupados],
        )


# RF-11: lo que ve el dueño en «Mis herramientas», con estado y motivo de moderación.
class MiHerramientaBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    descripcion: str
    materias: str | None
    conservacion: Conservacion
    precio_dia: Decimal
    deposito: Decimal
    estado: EstadoHerramienta
    oculta: bool
    motivo_oculta: str | None
    categoria: CategoriaResumen
    carreras: list[CarreraResumen]
    fotos: list[FotoResponse]


class MiHerramientaResponse(MiHerramientaBase):
    solicitudes_pendientes: int

    @classmethod
    def desde(cls, herramienta: Herramienta, solicitudes_pendientes: int) -> "MiHerramientaResponse":
        base = MiHerramientaBase.model_validate(herramienta)
        return cls(**base.model_dump(), solicitudes_pendientes=solicitudes_pendientes)
