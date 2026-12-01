from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from model.herramientas import Herramienta


# Nivel de negocio
class CategoriaBase(SQLModel):
    nombre: str = Field(unique=True, index=True, max_length=60)
    descripcion: str | None = None


# Nivel de base de datos
class Categoria(CategoriaBase, table=True):
    __tablename__ = "categoria"

    id: int | None = Field(default=None, primary_key=True)
    herramientas: list["Herramienta"] = Relationship(back_populates="categoria")
