# Nivel de API: lo que viaja por HTTP
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints

from model.herramientas import Conservacion, EstadoHerramienta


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


# RF-12: datos públicos del catálogo. El propietario va sin email ni teléfono.
class CategoriaResumen(BaseModel):
    id: int
    nombre: str


class CarreraResumen(BaseModel):
    id: int
    nombre: str


class PropietarioResumen(BaseModel):
    id: int
    nombre: str
    apellido: str


class HerramientaCatalogoResponse(BaseModel):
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


# RF-11: lo que ve el dueño en «Mis herramientas», con estado y motivo de moderación.
class MiHerramientaResponse(BaseModel):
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
