from datetime import UTC, datetime

from sqlalchemy import Column, LargeBinary
from sqlmodel import Field, SQLModel


# #130: el documento que acredita a un usuario como parte de la comunidad UTN (RF-01, RF-04).
# Tabla propia y no una columna de usuario: create_all crea las tablas nuevas, pero no agrega columnas.
# Nivel de base de datos. No tiene Base: el usuario no la escribe, se arma desde el archivo (reglas_constancias).
class Constancia(SQLModel, table=True):
    __tablename__ = "constancia"

    id: int | None = Field(default=None, primary_key=True)
    usuario_id: int = Field(foreign_key="usuario.id", unique=True, index=True)  # una por usuario
    archivo: str = Field(unique=True, max_length=60)  # uuid + extensión, nunca el nombre original (RNF-04)
    tipo: str = Field(max_length=20)  # application/pdf, image/jpeg, image/png o image/webp
    datos: bytes = Field(sa_column=Column(LargeBinary, nullable=False))
    subida_en: datetime = Field(default_factory=lambda: datetime.now(UTC))
    motivo_rechazo: str | None = Field(default=None, max_length=300)  # el ADMIN pidió otra
