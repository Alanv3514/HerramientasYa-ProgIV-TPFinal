from typing import Annotated

from fastapi import APIRouter, File, Form, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.routing import APIRoute

from api.model.registro import RegistroRequest, RegistroResponse
from dependencies import RegistroServiceDep
from model.usuarios import Usuario, UsuarioBase
from services.reglas_constancias import MAX_BYTES


class RutaRegistro(APIRoute):
    def get_route_handler(self):
        procesar = super().get_route_handler()

        async def validar(request: Request):
            try:
                return await procesar(request)
            except RequestValidationError as error:
                # RNF-01: FastAPI puede incluir el cuerpo completo en errores de validación.
                detalles = [
                    {"loc": e["loc"], "type": e["type"], "msg": "Dato de registro inválido"} for e in error.errors()
                ]
                raise RequestValidationError(detalles) from None

        return validar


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
