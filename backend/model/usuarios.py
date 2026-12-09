from datetime import UTC, datetime
from enum import Enum
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

from model.roles import Role, UsuarioRol

if TYPE_CHECKING:
    from model.herramientas import Herramienta


class EstadoUsuario(str, Enum):
    PENDIENTE = "PENDIENTE"
    VALIDADO = "VALIDADO"
    SUSPENDIDO = "SUSPENDIDO"


# Nivel de negocio
class UsuarioBase(SQLModel):
    nombre: str
    apellido: str
    email: str = Field(unique=True, index=True)
    telefono: str
    # Indexada: el borrado de una carrera cuenta sus usuarios (RF-24).
    carrera_id: int = Field(foreign_key="carrera.id", index=True)
    legajo: str


# Nivel de base de datos
class Usuario(UsuarioBase, table=True):
    __tablename__ = "usuario"

    id: int | None = Field(default=None, primary_key=True)
    password_hash: str
    estado: EstadoUsuario = EstadoUsuario.PENDIENTE
    creado_en: datetime = Field(default_factory=lambda: datetime.now(UTC))
    roles: list[Role] = Relationship(back_populates="usuarios", link_model=UsuarioRol)
    herramientas: list["Herramienta"] = Relationship(back_populates="propietario")


# Nivel de base de datos: el historial de validaciones y suspensiones (RF-04, RF-05)
class CambioEstadoUsuario(SQLModel, table=True):
    __tablename__ = "cambio_estado_usuario"

    id: int | None = Field(default=None, primary_key=True)
    usuario_id: int = Field(foreign_key="usuario.id", index=True)
    admin_id: int = Field(foreign_key="usuario.id")
    estado_anterior: EstadoUsuario
    estado_nuevo: EstadoUsuario
    motivo: str | None = None
    fecha: datetime = Field(default_factory=lambda: datetime.now(UTC))
