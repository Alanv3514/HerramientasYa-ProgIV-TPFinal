from datetime import date
from decimal import Decimal

from pydantic import BaseModel

from model.alquileres import EstadoAlquiler


class SolicitudAlquiler(BaseModel):
    herramienta_id: int
    fecha_inicio: date
    fecha_fin: date


class AlquilerCreado(BaseModel):
    id: int


class DevolucionResponse(BaseModel):
    dias_atraso: int
    recargo: Decimal
    deposito_devuelto: Decimal
    deuda: Decimal


class ReferenciaResponse(BaseModel):
    id: int
    nombre: str


class AlquilerListado(BaseModel):
    id: int
    estado: EstadoAlquiler
    fecha_inicio: date
    fecha_fin: date
    dias: int
    costo: Decimal
    deposito: Decimal
    herramienta: ReferenciaResponse
    otra_parte: ReferenciaResponse
