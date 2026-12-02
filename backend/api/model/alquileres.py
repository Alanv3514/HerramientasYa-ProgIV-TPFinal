from datetime import date

from pydantic import BaseModel


class SolicitudAlquiler(BaseModel):
    herramienta_id: int
    fecha_inicio: date
    fecha_fin: date


class AlquilerCreado(BaseModel):
    id: int
