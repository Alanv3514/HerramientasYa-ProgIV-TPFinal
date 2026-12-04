from pydantic import BaseModel, ConfigDict

from api.model.carreras import GetCarreraResponse
from model.usuarios import EstadoUsuario


class EstadoRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    estado: EstadoUsuario
    motivo: str | None = None


class UsuarioListado(BaseModel):
    id: int
    nombre: str
    apellido: str
    email: str
    legajo: str
    estado: EstadoUsuario
    carrera: GetCarreraResponse
