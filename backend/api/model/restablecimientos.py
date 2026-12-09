from pydantic import BaseModel, EmailStr, Field, SecretStr

from api.model.registro import PasswordNueva


class PedirRestablecimientoRequest(BaseModel):
    email: EmailStr


class RestablecerRequest(BaseModel):
    token: str = Field(min_length=1, max_length=100)
    password: PasswordNueva


class CambiarPasswordRequest(BaseModel):
    actual: SecretStr
    nueva: PasswordNueva


class MensajeResponse(BaseModel):
    msg: str
