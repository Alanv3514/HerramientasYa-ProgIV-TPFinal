from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

from model.herramientas import HerramientaCarrera

if TYPE_CHECKING:
    from model.herramientas import Herramienta


# Nivel de negocio
class CarreraBase(SQLModel):
    nombre: str = Field(unique=True, index=True, max_length=80)


# Nivel de base de datos
class Carrera(CarreraBase, table=True):
    __tablename__ = "carrera"

    id: int | None = Field(default=None, primary_key=True)
    herramientas: list["Herramienta"] = Relationship(back_populates="carreras", link_model=HerramientaCarrera)
