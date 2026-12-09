from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel

from api.model.calificaciones import PromedioResponse
from model.alquileres import EstadoAlquiler


class CreateAlquilerRequest(BaseModel):
    herramienta_id: int
    fecha_inicio: date
    fecha_fin: date


class CreateAlquilerResponse(BaseModel):
    id: int


class GetAlquilerResponse(BaseModel):
    id: int
    herramienta_id: int
    cliente_id: int
    estado: EstadoAlquiler
    fecha_inicio: date
    fecha_fin: date
    dias: int
    precio_dia: Decimal
    costo: Decimal
    deposito: Decimal
    creado_en: datetime
    # En null hasta que se registra la devolución (RF-18).
    fecha_devolucion: date | None
    dias_atraso: int | None
    recargo: Decimal | None
    deposito_devuelto: Decimal | None
    deuda: Decimal | None


class DevolucionResponse(BaseModel):
    dias_atraso: int
    recargo: Decimal
    deposito_devuelto: Decimal
    deuda: Decimal


class ReferenciaResponse(BaseModel):
    id: int
    nombre: str


class GetAlquileresResponse(BaseModel):
    id: int
    estado: EstadoAlquiler
    fecha_inicio: date
    fecha_fin: date
    dias: int
    costo: Decimal
    deposito: Decimal
    herramienta: ReferenciaResponse
    otra_parte: ReferenciaResponse
    calificado: bool  # si quien mira ya calificó a la otra parte (RN-09)
    reputacion_otra_parte: PromedioResponse  # #37: el cliente como cliente, o el propietario como propietario
