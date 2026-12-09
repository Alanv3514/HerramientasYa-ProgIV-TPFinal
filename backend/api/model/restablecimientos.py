from pydantic import BaseModel, EmailStr, Field, SecretStr

from api.model.registro import PasswordNueva


class PedirRestablecimiento(BaseModel):
    email: EmailStr


class Restablecer(BaseModel):
    token: str = Field(min_length=1, max_length=100)
    password: PasswordNueva


class CambiarPassword(BaseModel):
    actual: SecretStr
    nueva: PasswordNueva


class MensajeResponse(BaseModel):
    msg: str
