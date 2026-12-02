from datetime import UTC, date, datetime
from decimal import Decimal
from enum import Enum

from sqlmodel import Field, SQLModel


class EstadoAlquiler(str, Enum):
    SOLICITADO = "SOLICITADO"
    CONFIRMADO = "CONFIRMADO"
    EN_CURSO = "EN_CURSO"
    RECHAZADO = "RECHAZADO"
    CANCELADO = "CANCELADO"
    FINALIZADO = "FINALIZADO"


class Alquiler(SQLModel, table=True):
    __tablename__ = "alquiler"

    id: int | None = Field(default=None, primary_key=True)
    herramienta_id: int = Field(foreign_key="herramienta.id", index=True)
    cliente_id: int = Field(foreign_key="usuario.id", index=True)
    fecha_inicio: date = Field(index=True)
    fecha_fin: date = Field(index=True)
    dias: int
    precio_dia: Decimal = Field(max_digits=10, decimal_places=2)
    costo: Decimal = Field(max_digits=12, decimal_places=2)
    deposito: Decimal = Field(max_digits=10, decimal_places=2)
    estado: EstadoAlquiler = Field(default=EstadoAlquiler.SOLICITADO, index=True)
    creado_en: datetime = Field(default_factory=lambda: datetime.now(UTC))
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
