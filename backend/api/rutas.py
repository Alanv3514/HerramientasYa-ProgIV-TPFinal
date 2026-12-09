from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.routing import APIRoute


class RutaSinEco(APIRoute):
    """Ruta que recibe una contraseña: en un 422 no devuelve lo que llegó (RNF-01).

    FastAPI copia en cada error de validación el dato recibido ("input"). Esta clase deja solo dónde
    está el error y de qué tipo es, con un mensaje propio.
    """

    mensaje = "Dato inválido"

    def get_route_handler(self):
        procesar = super().get_route_handler()
        mensaje = self.mensaje

        async def validar(request: Request):
            try:
                return await procesar(request)
            except RequestValidationError as error:
                detalles = [{"loc": e["loc"], "type": e["type"], "msg": mensaje} for e in error.errors()]
                raise RequestValidationError(detalles) from None

        return validar
