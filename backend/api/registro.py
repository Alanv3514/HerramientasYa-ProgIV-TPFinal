from fastapi import APIRouter, Request
from fastapi.exceptions import RequestValidationError
from fastapi.routing import APIRoute

from api.model.registro import RegistroRequest, RegistroResponse
from dependencies import SessionDep
from repositories.registro import RegistroRepository
from services.registro import registrar_usuario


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


@router.post("/auth/register", status_code=201)
def registrar(datos: RegistroRequest, session: SessionDep) -> RegistroResponse:
    return RegistroResponse(id=registrar_usuario(datos, RegistroRepository(session)))
