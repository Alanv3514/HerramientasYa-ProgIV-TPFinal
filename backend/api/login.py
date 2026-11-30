from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from api.model.login import Login, LoginResponse
from dependencies import JWTServiceDep
from services.login import LoginService

router = APIRouter(tags=["Auth"])
LoginServiceDep = Annotated[LoginService, Depends(LoginService)]


@router.post("/auth/login", response_model=LoginResponse)
def login(req: Login, service: LoginServiceDep, jwt_service: JWTServiceDep) -> LoginResponse:
    usuario = service.login(req.email, req.password.get_secret_value())
    if not usuario:
        # Mismo mensaje para email y contraseña: no le decimos al atacante cuál acertó.
        raise HTTPException(status_code=401, detail="Email o contraseña incorrectos")
    return LoginResponse(msg="ok", token=jwt_service.create_access_token({"sub": usuario.email}))
