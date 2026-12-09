from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, EmailStr, Field, SecretStr, StringConstraints

Texto = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


def _hasta_72_bytes(valor: SecretStr) -> SecretStr:
    # bcrypt solo usa los primeros 72 bytes: más largo daría una contraseña que no es la que se eligió.
    if len(valor.get_secret_value().encode()) > 72:
        raise ValueError("La contraseña supera el máximo de 72 bytes de bcrypt")
    return valor


# RF-01: 8 caracteres como mínimo. La usan el registro, restablecer y cambiar la contraseña (#129).
PasswordNueva = Annotated[SecretStr, Field(min_length=8), AfterValidator(_hasta_72_bytes)]


class RegistroRequest(BaseModel):
    nombre: Texto
    apellido: Texto
    email: EmailStr
    password: PasswordNueva
    telefono: Texto
    carrera_id: int
    legajo: Texto
    roles: set[Literal["CLIENTE", "PROPIETARIO"]] = Field(min_length=1)


class RegistroResponse(BaseModel):
    id: int
