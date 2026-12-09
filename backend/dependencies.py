from typing import Annotated

from fastapi import Depends, HTTPException, Request
from sqlmodel import Session

from config import get_settings
from model.usuarios import Usuario
from repositories.database import get_session
from repositories.usuarios import UsuarioRepository
from services.jwt import JWTService

SessionDep = Annotated[Session, Depends(get_session)]
UsuarioRepositoryDep = Annotated[UsuarioRepository, Depends(UsuarioRepository)]


def get_jwt_service() -> JWTService:
    settings = get_settings()
    return JWTService(settings.jwt_secret_key, expire_minutes=settings.jwt_expire_minutes)


JWTServiceDep = Annotated[JWTService, Depends(get_jwt_service)]


def get_current_user(request: Request, repo: UsuarioRepositoryDep) -> Usuario:
    payload = getattr(request.state, "jwt_payload", None)
    if not payload:
        raise HTTPException(401, "Falta el token de acceso")
    usuario = repo.get_by_email(payload["sub"])
    if usuario is None:
        raise HTTPException(401, "Usuario no encontrado")
    return usuario


CurrentUserDep = Annotated[Usuario, Depends(get_current_user)]


def get_current_user_optional(
    request: Request, repo: UsuarioRepositoryDep, jwt: JWTServiceDep
) -> Usuario | None:
    # Ruta pública que necesita saber si quien mira es el dueño (RF-14, RF-23).
    authorization = request.headers.get("Authorization")
    if not authorization or not authorization.startswith("Bearer "):
        return None
    payload = jwt.decode_token(authorization.removeprefix("Bearer "))
    if payload is None:
        return None
    return repo.get_by_email(payload["sub"])


OptionalUserDep = Annotated[Usuario | None, Depends(get_current_user_optional)]


def get_current_user_id(usuario: CurrentUserDep) -> int:
    return usuario.id


CurrentUserIdDep = Annotated[int, Depends(get_current_user_id)]


# Abajo por el ciclo dependencies ↔ repositories, como en la cátedra.
from repositories.carreras import CarreraRepository  # noqa: E402

CarreraRepositoryDep = Annotated[CarreraRepository, Depends(CarreraRepository)]

from services.carreras import CarreraService, CarreraServiceInterface  # noqa: E402

CarreraServiceDep = Annotated[CarreraServiceInterface, Depends(CarreraService)]

from repositories.categorias import CategoriaRepository  # noqa: E402

CategoriaRepositoryDep = Annotated[CategoriaRepository, Depends(CategoriaRepository)]

from services.categorias import CategoriaService, CategoriaServiceInterface  # noqa: E402

CategoriaServiceDep = Annotated[CategoriaServiceInterface, Depends(CategoriaService)]

from repositories.herramientas import HerramientaRepository  # noqa: E402

HerramientaRepositoryDep = Annotated[HerramientaRepository, Depends(HerramientaRepository)]

# Antes de services.herramientas: su constructor depende de AlquilerRepositoryDep.
from repositories.alquileres import AlquilerRepository  # noqa: E402

AlquilerRepositoryDep = Annotated[AlquilerRepository, Depends(AlquilerRepository)]

from services.herramientas import HerramientaService, HerramientaServiceInterface  # noqa: E402

HerramientaServiceDep = Annotated[HerramientaServiceInterface, Depends(HerramientaService)]

from services.alquileres import AlquilerService, AlquilerServiceInterface  # noqa: E402

AlquilerServiceDep = Annotated[AlquilerServiceInterface, Depends(AlquilerService)]

from repositories.transiciones import TransicionRepository  # noqa: E402

TransicionRepositoryDep = Annotated[TransicionRepository, Depends(TransicionRepository)]

from services.transiciones import TransicionService, TransicionServiceInterface  # noqa: E402

TransicionServiceDep = Annotated[TransicionServiceInterface, Depends(TransicionService)]

from services.perfil import PerfilService, PerfilServiceInterface  # noqa: E402

PerfilServiceDep = Annotated[PerfilServiceInterface, Depends(PerfilService)]

from repositories.administracion import AdministracionRepository  # noqa: E402

AdministracionRepositoryDep = Annotated[AdministracionRepository, Depends(AdministracionRepository)]

from services.administracion import AdministracionService, AdministracionServiceInterface  # noqa: E402

AdministracionServiceDep = Annotated[AdministracionServiceInterface, Depends(AdministracionService)]

from repositories.calificaciones import CalificacionRepository  # noqa: E402

CalificacionRepositoryDep = Annotated[CalificacionRepository, Depends(CalificacionRepository)]

from services.calificaciones import CalificacionService, CalificacionServiceInterface  # noqa: E402

CalificacionServiceDep = Annotated[CalificacionServiceInterface, Depends(CalificacionService)]

from repositories.historial import HistorialRepository  # noqa: E402

HistorialRepositoryDep = Annotated[HistorialRepository, Depends(HistorialRepository)]

from services.historial import HistorialService, HistorialServiceInterface  # noqa: E402

HistorialServiceDep = Annotated[HistorialServiceInterface, Depends(HistorialService)]

from repositories.registro import RegistroRepository  # noqa: E402

RegistroRepositoryDep = Annotated[RegistroRepository, Depends(RegistroRepository)]

from services.registro import RegistroService, RegistroServiceInterface  # noqa: E402

RegistroServiceDep = Annotated[RegistroServiceInterface, Depends(RegistroService)]

from services.login import LoginService, LoginServiceInterface  # noqa: E402

LoginServiceDep = Annotated[LoginServiceInterface, Depends(LoginService)]

from repositories.fotos import FotoRepository  # noqa: E402

FotoRepositoryDep = Annotated[FotoRepository, Depends(FotoRepository)]

from services.fotos import FotoService, FotoServiceInterface  # noqa: E402

FotoServiceDep = Annotated[FotoServiceInterface, Depends(FotoService)]

from repositories.constancias import ConstanciaRepository  # noqa: E402

ConstanciaRepositoryDep = Annotated[ConstanciaRepository, Depends(ConstanciaRepository)]

from services.constancias import ConstanciaService, ConstanciaServiceInterface  # noqa: E402

ConstanciaServiceDep = Annotated[ConstanciaServiceInterface, Depends(ConstanciaService)]

from services.moderacion import ModeracionService, ModeracionServiceInterface  # noqa: E402

ModeracionServiceDep = Annotated[ModeracionServiceInterface, Depends(ModeracionService)]

from repositories.restablecimientos import RestablecimientoRepository  # noqa: E402

RestablecimientoRepositoryDep = Annotated[RestablecimientoRepository, Depends(RestablecimientoRepository)]

from services.restablecimientos import RestablecimientoService, RestablecimientoServiceInterface  # noqa: E402

RestablecimientoServiceDep = Annotated[RestablecimientoServiceInterface, Depends(RestablecimientoService)]

from utils.email import EnviadorEmail  # noqa: E402


def get_enviador() -> EnviadorEmail:
    return EnviadorEmail(get_settings())


EnviadorDep = Annotated[EnviadorEmail, Depends(get_enviador)]  # los tests lo cambian por uno que no envía
