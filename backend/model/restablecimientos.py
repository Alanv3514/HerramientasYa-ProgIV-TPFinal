from datetime import datetime

from sqlmodel import Field, SQLModel


# Nivel de base de datos. No tiene Base: lo arma el servicio, nunca llega desde la API.
class TokenRestablecimiento(SQLModel, table=True):
    """#129: un pedido de restablecer la contraseña (RF-25). Tabla nueva: no hay migraciones."""

    __tablename__ = "token_restablecimiento"

    id: int | None = Field(default=None, primary_key=True)
    usuario_id: int = Field(foreign_key="usuario.id", index=True)
    # Solo el hash: el token viaja en el email y nunca se guarda tal cual.
    token_hash: str = Field(unique=True, index=True, max_length=64)
    vence_en: datetime
    usado_en: datetime | None = None  # un solo uso
