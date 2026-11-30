import jwt
import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine, select

from api.middlewares.auth import JWTAuthMW
from api.middlewares.protected import protected
from api.permisos import permission_check, usuario_habilitado
from dependencies import CurrentUserIdDep, get_jwt_service
from main import app
from model import permisos as P
from model.roles import Role
from model.usuarios import EstadoUsuario, Usuario
from repositories.database import get_session
from repositories.seed import seed_roles_y_permisos
from utils.hash import hash_password

EMAIL = "ana@example.org"


@pytest.fixture
def sesion():
    motor = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    SQLModel.metadata.create_all(motor)
    with Session(motor) as db:
        seed_roles_y_permisos(db)
        usuario = Usuario(
            nombre="Ana",
            apellido="Paz",
            telefono="123",
            carrera_id=1,
            legajo="01",
            email=EMAIL,
            password_hash=hash_password("prueba123"),
        )
        usuario.roles = [db.exec(select(Role).where(Role.name == P.CLIENTE)).one()]
        db.add(usuario)
        db.commit()
        yield db
    motor.dispose()


def test_login(client, sesion, monkeypatch):
    monkeypatch.setitem(app.dependency_overrides, get_session, lambda: sesion)
    credenciales = {"email": EMAIL, "password": "prueba123"}
    respuesta = client.post("/auth/login", json=credenciales)
    assert respuesta.status_code == 200
    assert set(respuesta.json()) == {"msg", "token"}
    payload = get_jwt_service().decode_token(respuesta.json()["token"])
    assert set(payload) == {"exp", "sub"}
    assert payload["sub"] == EMAIL
    for cambio in [{"email": "otro@example.org"}, {"password": "incorrecta"}]:
        fallo = client.post("/auth/login", json=credenciales | cambio)
        assert fallo.status_code == 401
        assert fallo.json()["detail"] == "Email o contraseña incorrectos"
    usuario = sesion.exec(select(Usuario)).one()
    usuario.estado = EstadoUsuario.SUSPENDIDO
    sesion.commit()
    assert client.post("/auth/login", json=credenciales).status_code == 403


def test_ruta_protegida(sesion):
    prueba = FastAPI(dependencies=[Depends(JWTAuthMW().check_jwt)])
    prueba.dependency_overrides[get_session] = lambda: sesion

    @prueba.get("/", dependencies=[Depends(permission_check(P.SOLICITAR_ALQUILERES)), Depends(usuario_habilitado)])
    @protected
    def privada(me_id: CurrentUserIdDep):
        return me_id

    cliente = TestClient(prueba)
    servicio = get_jwt_service()
    token = servicio.create_access_token({"sub": EMAIL})
    assert cliente.get("/").status_code == 401
    vencido = jwt.encode({"sub": EMAIL, "exp": 1}, servicio.secret_key, algorithm=servicio.algorithm)
    for invalido in [vencido, token + "abc"]:
        assert cliente.get("/", headers={"Authorization": f"Bearer {invalido}"}).status_code == 401
    headers = {"Authorization": f"Bearer {token}"}
    assert cliente.get("/", headers=headers).status_code == 403
    usuario = sesion.exec(select(Usuario)).one()
    usuario.estado = EstadoUsuario.VALIDADO
    sesion.commit()
    respuesta = cliente.get("/", headers=headers)
    assert respuesta.status_code == 200
    assert respuesta.json() == usuario.id
    usuario.roles = []
    sesion.commit()
    assert cliente.get("/", headers=headers).status_code == 403
