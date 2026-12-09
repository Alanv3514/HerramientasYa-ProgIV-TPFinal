from pydantic import BaseModel, ConfigDict, field_validator

from api.model.carreras import GetCarreraResponse
from api.model.constancias import ConstanciaResumen
from api.model.registro import Texto
from model.usuarios import EstadoUsuario


class PerfilResponse(BaseModel):
    id: int
    nombre: str
    apellido: str
    email: str
    telefono: str
    legajo: str
    estado: EstadoUsuario
    carrera: GetCarreraResponse
    roles: list[str]
    permisos: list[str]
    constancia: ConstanciaResumen | None = None  # #130


class EditarPerfilRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    nombre: Texto | None = None
    apellido: Texto | None = None
    telefono: Texto | None = None

    @field_validator("nombre", "apellido", "telefono")
    @classmethod
    def rechazar_nulo(cls, valor):
        if valor is None:
            raise ValueError("El dato no puede ser nulo")
        return valor


class AgregarRolRequest(BaseModel):
    rol: str
