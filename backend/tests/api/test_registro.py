import pytest
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine, select

from main import app
from model.carreras import Carrera
from model.constancias import Constancia
from model.usuarios import EstadoUsuario, Usuario
from repositories.database import get_session
from repositories.seed import seed_roles_y_permisos
from services.reglas_constancias import MAX_BYTES
from utils.hash import verify_password

DATOS = dict(
    nombre="Ana",
    apellido="Paz",
    email="ana@example.org",
    password="prueba-segura",
    telefono="123",
    carrera_id=1,
    legajo="001",
    roles=["CLIENTE", "PROPIETARIO"],
)
PDF = b"%PDF-1.4 constancia de prueba"


def registrar(client, datos, constancia: bytes | None = PDF, nombre="constancia.pdf"):
    # #130: el registro es un formulario con la constancia adjunta.
    archivos = {"constancia": (nombre, constancia, "application/pdf")} if constancia is not None else None
    return client.post("/auth/register", data=datos, files=archivos)


@pytest.fixture
def db(monkeypatch):
    engine = create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
    SQLModel.metadata.create_all(engine)
    with Session(engine) as sesion:
        sesion.add(Carrera(id=1, nombre="Electrónica"))
        seed_roles_y_permisos(sesion)
        monkeypatch.setitem(app.dependency_overrides, get_session, lambda: sesion)
        yield sesion
    engine.dispose()


def test_registro_y_email_duplicado(client, db):
    respuesta = registrar(client, DATOS)
    assert respuesta.status_code == 201
    usuario = db.exec(select(Usuario)).one()
    assert respuesta.json() == {"id": usuario.id}
    assert usuario.estado == EstadoUsuario.PENDIENTE
    assert usuario.legajo == "001"
    assert {r.name for r in usuario.roles} == set(DATOS["roles"])
    assert verify_password(DATOS["password"], usuario.password_hash)
    assert registrar(client, DATOS).status_code == 409
    assert len(db.exec(select(Usuario)).all()) == 1
    # #130: la constancia quedó guardada con un nombre del sistema, no con el que mandó el usuario.
    constancia = db.exec(select(Constancia)).one()
    assert constancia.usuario_id == usuario.id
    assert constancia.tipo == "application/pdf"
    assert constancia.archivo.endswith(".pdf") and constancia.archivo != "constancia.pdf"
    assert constancia.datos == PDF


@pytest.mark.parametrize(
    ("cambio", "estado"),
    [
        ({"email": "invalido"}, 422),
        ({"password": "corta"}, 422),
        ({"legajo": "  "}, 422),
        ({"carrera_id": 99}, 400),
        ({"roles": []}, 422),
        ({"roles": ["CLIENTE", "ADMIN"]}, 422),
        ({"roles": ["OTRO"]}, 422),
        ({"password": "ñ" * 37}, 422),
    ],
)
def test_registro_invalido(client, db, cambio, estado):
    datos = DATOS | cambio
    respuesta = registrar(client, datos)
    assert respuesta.status_code == estado
    assert datos["password"] not in respuesta.text
    assert db.exec(select(Usuario)).first() is None


@pytest.mark.parametrize(
    ("constancia", "estado", "mensaje"),
    [
        (None, 422, None),  # sin constancia no se crea la cuenta
        (b"", 400, "Subí la constancia"),
        (b"un texto renombrado a .pdf", 400, "tiene que ser un PDF"),
        (b"%PDF-" + b"x" * MAX_BYTES, 400, "supera los 2 MB"),
    ],
)
def test_registro_sin_constancia_valida_no_crea_la_cuenta(client, db, constancia, estado, mensaje):
    respuesta = registrar(client, DATOS, constancia)
    assert respuesta.status_code == estado
    if mensaje:
        assert mensaje in respuesta.json()["detail"]
    assert db.exec(select(Usuario)).first() is None
    assert db.exec(select(Constancia)).first() is None


def test_registro_acepta_una_imagen(client, db):
    png = b"\x89PNG\r\n\x1a\n" + b"datos"
    assert registrar(client, DATOS, png, "foto.png").status_code == 201
    assert db.exec(select(Constancia)).one().tipo == "image/png"
