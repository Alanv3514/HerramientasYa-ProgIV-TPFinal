# Nivel de API: lo que viaja por HTTP
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

from api.model.herramientas import CategoriaResumen, PropietarioResumen
from model.herramientas import EstadoHerramienta


class ModeracionRequest(BaseModel):
    oculta: bool
    motivo: Annotated[str, StringConstraints(strip_whitespace=True, max_length=300)] | None = None


class HerramientaModeradaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    estado: EstadoHerramienta
    oculta: bool
    motivo_oculta: str | None
    categoria: CategoriaResumen
    propietario: PropietarioResumen
