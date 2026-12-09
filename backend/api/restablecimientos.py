# #129: restablecer la contraseña con un link por email y cambiarla desde Mi perfil (RF-25).
from functools import lru_cache
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request
from fastapi.security import HTTPBearer

from api.middlewares.protected import protected
from api.model.login import LoginResponse
from api.model.restablecimientos import (
    CambiarPasswordRequest,
    MensajeResponse,
    PedirRestablecimientoRequest,
    RestablecerRequest,
)
from api.rutas import RutaSinEco
from dependencies import CurrentUserDep, EnviadorDep, JWTServiceDep, PerfilServiceDep, RestablecimientoServiceDep
from services.intentos_login import IntentosLogin

# Las tres rutas reciben una contraseña o un token: un 422 no los devuelve (RNF-01).
router = APIRouter(tags=["Auth"], route_class=RutaSinEco)

PEDIDO_RECIBIDO = (
    "Si el email está registrado, te enviamos un link para elegir una contraseña nueva. Vence en 30 minutos."
)


@lru_cache
def get_intentos_restablecimiento() -> IntentosLogin:
    # Un contador aparte del login, con la misma ventana: 5 pedidos cada 15 minutos por IP (RNF-06).
    return IntentosLogin()


@router.post("/auth/password/olvido", status_code=202)
def pedir_restablecimiento(
    request: Request,
    datos: PedirRestablecimientoRequest,
    intentos: Annotated[IntentosLogin, Depends(get_intentos_restablecimiento)],
    servicio: RestablecimientoServiceDep,
    enviador: EnviadorDep,
    tareas: BackgroundTasks,
) -> MensajeResponse:
    ip = request.client.host if request.client else "desconocida"
    if intentos.bloqueada(ip, registrar_fallo=True):  # cuenta cada pedido, no solo los fallidos
        raise HTTPException(429, "Hiciste muchos pedidos seguidos. Probá de nuevo en 15 minutos")
    email = servicio.pedir(datos.email)
    if email:
        # Se envía después de responder: así la respuesta tarda lo mismo exista o no la cuenta.
        tareas.add_task(enviador.enviar, email)
    return MensajeResponse(msg=PEDIDO_RECIBIDO)


@router.post("/auth/password/restablecer")
def restablecer(datos: RestablecerRequest, servicio: RestablecimientoServiceDep, jwt: JWTServiceDep) -> LoginResponse:
    usuario = servicio.restablecer(datos.token, datos.password.get_secret_value())
    # Entra directo con la contraseña nueva, como después del login (RF-02).
    return LoginResponse(msg="ok", token=jwt.create_access_token({"sub": usuario.email}))


@router.put("/me/password", status_code=204, dependencies=[Depends(HTTPBearer())])
@protected
def cambiar_password(datos: CambiarPasswordRequest, usuario: CurrentUserDep, servicio: PerfilServiceDep):
    servicio.cambiar_password(usuario, datos.actual.get_secret_value(), datos.nueva.get_secret_value())
