# Nivel de API: lo que viaja por HTTP
from typing import Annotated

from pydantic import BaseModel, StringConstraints


class CreateCategoriaRequest(BaseModel):
    # Sin espacios de más, para que "Electrónica " no pase como otra categoría.
    nombre: Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=60)]
    descripcion: str | None = None


class CreateCategoriaResponse(BaseModel):
    id: int


class GetCategoriaResponse(BaseModel):
    id: int
    nombre: str
    descripcion: str | None


class DeleteCategoriaResponse(BaseModel):
    msg: str
