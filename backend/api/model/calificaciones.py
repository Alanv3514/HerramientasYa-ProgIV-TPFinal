# Nivel de API: lo que viaja por HTTP
from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints


class CreateCalificacionRequest(BaseModel):
    puntaje: int = Field(ge=1, le=5)
    comentario: Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)] | None = None


class CreateCalificacionResponse(BaseModel):
    id: int


class PromedioResponse(BaseModel):
    promedio: float | None  # None: todavía no tiene calificaciones en ese rol
    cantidad: int

    @classmethod
    def desde(cls, valor: tuple[float, int] | None) -> "PromedioResponse":
        # Sin calificaciones en ese rol, la base no devuelve fila: promedio None y cantidad 0.
        promedio, cantidad = valor or (None, 0)
        return cls(promedio=promedio, cantidad=cantidad)


class ResenaResponse(BaseModel):
    puntaje: int
    comentario: str | None
    fecha: datetime
    rol_calificado: str
    autor: str  # solo el nombre: la ruta es pública


# Solo el nombre: la ruta es pública. Sin email, teléfono ni legajo.
class UsuarioPublico(BaseModel):
    id: int
    nombre: str
    apellido: str


class ReputacionResponse(BaseModel):
    usuario: UsuarioPublico
    como_propietario: PromedioResponse
    como_cliente: PromedioResponse
    resenas: list[ResenaResponse]
