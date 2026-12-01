from datetime import UTC, datetime
from decimal import Decimal
from enum import Enum
from typing import TYPE_CHECKING

from sqlalchemy import Index
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from model.carreras import Carrera
    from model.categorias import Categoria
    from model.usuarios import Usuario


class Conservacion(str, Enum):
    NUEVA = "NUEVA"
    MUY_BUENA = "MUY_BUENA"
    BUENA = "BUENA"
    CON_DETALLES = "CON_DETALLES"


class EstadoHerramienta(str, Enum):
    ACTIVA = "ACTIVA"
    INACTIVA = "INACTIVA"
    FUERA_DE_SERVICIO = "FUERA_DE_SERVICIO"


# Tabla intermedia Herramienta <-> Carrera (muchos a muchos), como usuario_rol.
class HerramientaCarrera(SQLModel, table=True):
    __tablename__ = "herramienta_carrera"

    herramienta_id: int = Field(foreign_key="herramienta.id", primary_key=True)
    carrera_id: int = Field(foreign_key="carrera.id", primary_key=True)


# Nivel de negocio
class HerramientaBase(SQLModel):
    nombre: str = Field(max_length=120)
    descripcion: str
    # RF-07: texto libre opcional ("Electrónica I, Taller de soldadura").
    materias: str | None = None
    conservacion: Conservacion
    # Montos como Decimal para no arrastrar errores de redondeo (sección 6).
    precio_dia: Decimal = Field(max_digits=10, decimal_places=2)
    deposito: Decimal = Field(max_digits=10, decimal_places=2)
    categoria_id: int = Field(foreign_key="categoria.id", index=True)


# Nivel de base de datos
class Herramienta(HerramientaBase, table=True):
    __tablename__ = "herramienta"
    # RNF-08: el catálogo filtra por categoría y estado en la misma consulta.
    __table_args__ = (Index("ix_herramienta_categoria_estado", "categoria_id", "estado"),)

    id: int | None = Field(default=None, primary_key=True)
    propietario_id: int = Field(foreign_key="usuario.id", index=True)
    estado: EstadoHerramienta = Field(default=EstadoHerramienta.ACTIVA, index=True)
    # RF-23: la moderación del ADMIN oculta la publicación sin borrarla.
    oculta: bool = Field(default=False, index=True)
    motivo_oculta: str | None = None
    creado_en: datetime = Field(default_factory=lambda: datetime.now(UTC))

    categoria: "Categoria" = Relationship(back_populates="herramientas")
    propietario: "Usuario" = Relationship(back_populates="herramientas")
    carreras: list["Carrera"] = Relationship(back_populates="herramientas", link_model=HerramientaCarrera)
