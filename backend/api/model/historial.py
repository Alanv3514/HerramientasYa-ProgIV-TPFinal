# Nivel de API: lo que viaja por HTTP
from datetime import date
from decimal import Decimal

from pydantic import BaseModel

from api.model.alquileres import ReferenciaResponse


class AlquilerFinalizadoResponse(BaseModel):
    id: int
    fecha_inicio: date
    fecha_fin: date
    fecha_devolucion: date
    dias: int
    costo: Decimal
    recargo: Decimal
    herramienta: ReferenciaResponse
    otra_parte: ReferenciaResponse


class HistorialResponse(BaseModel):
    total: Decimal  # costo más recargo de todos los alquileres, no solo de esta página
    cantidad: int
    alquileres: list[AlquilerFinalizadoResponse]
