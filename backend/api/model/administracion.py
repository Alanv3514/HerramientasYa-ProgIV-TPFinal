from pydantic import BaseModel, ConfigDict

from api.model.carreras import GetCarreraResponse
from api.model.constancias import ConstanciaResumen
from model.usuarios import EstadoUsuario


class EstadoRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    estado: EstadoUsuario
    motivo: str | None = None


class GetUsuariosResponse(BaseModel):
    id: int
    nombre: str
    apellido: str
    email: str
    legajo: str
    estado: EstadoUsuario
    carrera: GetCarreraResponse
    constancia: ConstanciaResumen | None = None  # #130: None si todavía no subió ninguna
