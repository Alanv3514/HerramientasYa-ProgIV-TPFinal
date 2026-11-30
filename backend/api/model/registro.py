from typing import Annotated, Literal

from pydantic import BaseModel, EmailStr, Field, SecretStr, StringConstraints, field_validator

Texto = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class RegistroRequest(BaseModel):
    nombre: Texto
    apellido: Texto
    email: EmailStr
    password: SecretStr = Field(min_length=8)
    telefono: Texto
    carrera_id: int
    legajo: Texto
    roles: set[Literal["CLIENTE", "PROPIETARIO"]] = Field(min_length=1)

    @field_validator("password")
    @classmethod
    def validar_longitud_bcrypt(cls, valor: SecretStr) -> SecretStr:
        if len(valor.get_secret_value().encode()) > 72:
            raise ValueError("La contraseña supera el máximo de 72 bytes de bcrypt")
        return valor


class RegistroResponse(BaseModel):
    id: int
