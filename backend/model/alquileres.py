from datetime import UTC, date, datetime
from decimal import Decimal
from enum import Enum

from sqlalchemy import Index
from sqlmodel import Field, SQLModel


class EstadoAlquiler(str, Enum):
    SOLICITADO = "SOLICITADO"
    CONFIRMADO = "CONFIRMADO"
    EN_CURSO = "EN_CURSO"
    RECHAZADO = "RECHAZADO"
    CANCELADO = "CANCELADO"
    FINALIZADO = "FINALIZADO"


# RN-04/RN-11: los estados que ocupan la herramienta en un rango de fechas.
OCUPADOS = (EstadoAlquiler.CONFIRMADO, EstadoAlquiler.EN_CURSO)


# Nivel de negocio. Los montos se copian al solicitar: no cambian si después cambia el precio (RN-05).
class AlquilerBase(SQLModel):
    herramienta_id: int = Field(foreign_key="herramienta.id", index=True)
    fecha_inicio: date = Field(index=True)
    fecha_fin: date = Field(index=True)
    dias: int
    precio_dia: Decimal = Field(max_digits=10, decimal_places=2)
    costo: Decimal = Field(max_digits=12, decimal_places=2)
    deposito: Decimal = Field(max_digits=10, decimal_places=2)


# Nivel de base de datos
class Alquiler(AlquilerBase, table=True):
    __tablename__ = "alquiler"
    # Acelera el filtro de disponibilidad por herramienta y rango (RF-13, RF-14).
    __table_args__ = (Index("ix_alquiler_herramienta_fechas", "herramienta_id", "fecha_inicio", "fecha_fin"),)

    id: int | None = Field(default=None, primary_key=True)
    cliente_id: int = Field(foreign_key="usuario.id", index=True)
    estado: EstadoAlquiler = Field(default=EstadoAlquiler.SOLICITADO, index=True)
    creado_en: datetime = Field(default_factory=lambda: datetime.now(UTC))
    # Se completan al registrar la devolución (RF-18).
    fecha_devolucion: date | None = None
    dias_atraso: int | None = None
    recargo: Decimal | None = Field(default=None, decimal_places=2)
    deposito_devuelto: Decimal | None = Field(default=None, decimal_places=2)
    deuda: Decimal | None = Field(default=None, decimal_places=2)


class HistorialEstadoAlquiler(SQLModel, table=True):
    __tablename__ = "historial_estado_alquiler"

    id: int | None = Field(default=None, primary_key=True)
    alquiler_id: int = Field(foreign_key="alquiler.id", index=True)
    usuario_id: int = Field(foreign_key="usuario.id")
    estado_anterior: EstadoAlquiler | None = None
    estado_nuevo: EstadoAlquiler
    fecha: datetime = Field(default_factory=lambda: datetime.now(UTC))
