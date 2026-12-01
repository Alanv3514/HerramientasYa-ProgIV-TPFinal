from sqlmodel import Field, SQLModel


# Nivel de negocio
class CarreraBase(SQLModel):
    nombre: str = Field(unique=True, index=True, max_length=80)


# Nivel de base de datos
class Carrera(CarreraBase, table=True):
    __tablename__ = "carrera"

    id: int | None = Field(default=None, primary_key=True)
