from datetime import UTC, datetime

from sqlmodel import Field, SQLModel, UniqueConstraint


# Nivel de negocio
class CalificacionBase(SQLModel):
    puntaje: int = Field(ge=1, le=5)
    comentario: str | None = Field(default=None, max_length=500)


# Nivel de base de datos. Tiene datos propios (puntaje, fecha): es una entidad, no un link_model.
class Calificacion(CalificacionBase, table=True):
    __tablename__ = "calificacion"
    # RN-09: una calificación por parte y por alquiler. Lo garantiza la base, también con dos pedidos a la vez.
    __table_args__ = (UniqueConstraint("alquiler_id", "autor_id"),)

    id: int | None = Field(default=None, primary_key=True)
    alquiler_id: int = Field(foreign_key="alquiler.id", index=True)
    autor_id: int = Field(foreign_key="usuario.id")
    calificado_id: int = Field(foreign_key="usuario.id", index=True)
    rol_calificado: str  # PROPIETARIO o CLIENTE (model/permisos.py)
    fecha: datetime = Field(default_factory=lambda: datetime.now(UTC))
