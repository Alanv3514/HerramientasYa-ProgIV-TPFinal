# Nivel de API: lo que viaja por HTTP
from typing import Annotated

from pydantic import BaseModel, StringConstraints


class CreateCarreraRequest(BaseModel):
    # Sin espacios de más, para que "Electrónica " no pase como otra carrera.
    nombre: Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=80)]


class CreateCarreraResponse(BaseModel):
    id: int


class GetCarreraResponse(BaseModel):
    id: int
    nombre: str


class DeleteCarreraResponse(BaseModel):
    msg: str
