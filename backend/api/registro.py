from typing import Annotated

from fastapi import APIRouter, File, Form, UploadFile

from api.model.registro import RegistroRequest, RegistroResponse
from api.rutas import RutaSinEco
from dependencies import RegistroServiceDep
from model.usuarios import Usuario, UsuarioBase
from services.reglas_constancias import MAX_BYTES


class RutaRegistro(RutaSinEco):
    # RNF-01: FastAPI puede incluir el cuerpo completo en errores de validación.
    mensaje = "Dato de registro inválido"


router = APIRouter(tags=["Auth"], route_class=RutaRegistro)


# #130: multipart/form-data, porque lleva la constancia de alumno regular o de egreso, que es obligatoria.
@router.post("/auth/register", response_model=RegistroResponse, status_code=201)
def registrar(
    datos: Annotated[RegistroRequest, Form()], service: RegistroServiceDep, constancia: UploadFile = File(...)
) -> Usuario:
    base = UsuarioBase(**datos.model_dump(exclude={"roles", "password"}))
    # Lee un byte más que el máximo: alcanza para saber si se pasa, sin cargar un archivo enorme.
    archivo = constancia.file.read(MAX_BYTES + 1)
    return service.registrar(base, datos.password.get_secret_value(), datos.roles, archivo)
