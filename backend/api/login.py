from functools import lru_cache
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request

from api.model.login import Login, LoginResponse
from dependencies import JWTServiceDep, LoginServiceDep
from services.intentos_login import IntentosLogin

router = APIRouter(tags=["Auth"])


@lru_cache
def get_intentos() -> IntentosLogin:
    return IntentosLogin()


@router.post("/auth/login", response_model=LoginResponse)
def login(
    request: Request,
    intentos: Annotated[IntentosLogin, Depends(get_intentos)],
    req: Login,
    service: LoginServiceDep,
    jwt_service: JWTServiceDep,
) -> LoginResponse:
    ip = request.client.host if request.client else "desconocida"
    if intentos.bloqueada(ip):
        raise HTTPException(429, "Demasiados intentos de login")
    usuario = service.login(req.email, req.password.get_secret_value())
    if not usuario:
        if intentos.bloqueada(ip, registrar_fallo=True):
            raise HTTPException(429, "Demasiados intentos de login")
        # Mismo mensaje para email y contraseña: no le decimos al atacante cuál acertó.
        raise HTTPException(status_code=401, detail="Email o contraseña incorrectos")
    return LoginResponse(msg="ok", token=jwt_service.create_access_token({"sub": usuario.email}))
