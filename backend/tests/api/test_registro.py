import pytest
from sqlalchemy import Column, Integer, MetaData, Table
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine, select

from main import app
from model.usuarios import EstadoUsuario, Usuario
from repositories.database import get_session
from repositories.seed import seed_roles_y_permisos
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


@pytest.fixture
def db(monkeypatch):
    engine = create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
    SQLModel.metadata.create_all(engine)
    # Contrato mínimo del catálogo de la #10, aislado de los modelos de producción.
    carrera = Table("carrera", MetaData(), Column("id", Integer, primary_key=True))
    carrera.create(engine, checkfirst=True)
    with Session(engine) as sesion:
        sesion.execute(carrera.insert().values(id=1))
        seed_roles_y_permisos(sesion)
        monkeypatch.setitem(app.dependency_overrides, get_session, lambda: sesion)
        yield sesion
    engine.dispose()


def test_registro_y_email_duplicado(client, db):
    respuesta = client.post("/auth/register", json=DATOS)
    assert respuesta.status_code == 201
    usuario = db.exec(select(Usuario)).one()
    assert respuesta.json() == {"id": usuario.id}
    assert usuario.estado == EstadoUsuario.PENDIENTE
    assert usuario.legajo == "001"
    assert {r.name for r in usuario.roles} == set(DATOS["roles"])
    assert verify_password(DATOS["password"], usuario.password_hash)
    assert client.post("/auth/register", json=DATOS).status_code == 409
    assert len(db.exec(select(Usuario)).all()) == 1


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
    respuesta = client.post("/auth/register", json=datos)
    assert respuesta.status_code == estado
    assert datos["password"] not in respuesta.text
    assert db.exec(select(Usuario)).first() is None
