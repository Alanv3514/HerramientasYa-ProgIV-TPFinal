from sqlmodel import Field, SQLModel


# Nivel de negocio
class CategoriaBase(SQLModel):
    nombre: str = Field(unique=True, index=True, max_length=60)
    descripcion: str | None = None


# Nivel de base de datos
class Categoria(CategoriaBase, table=True):
    __tablename__ = "categoria"

    id: int | None = Field(default=None, primary_key=True)
