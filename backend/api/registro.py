from fastapi import APIRouter, Request
from fastapi.exceptions import RequestValidationError
from fastapi.routing import APIRoute

from api.model.registro import RegistroRequest, RegistroResponse
from dependencies import RegistroServiceDep
from model.usuarios import Usuario, UsuarioBase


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


@router.post("/auth/register", response_model=RegistroResponse, status_code=201)
def registrar(datos: RegistroRequest, service: RegistroServiceDep) -> Usuario:
    base = UsuarioBase(**datos.model_dump(exclude={"roles", "password"}))
    return service.registrar(base, datos.password.get_secret_value(), datos.roles)
