import pytest
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine, select

from dependencies import get_jwt_service
from main import app
from model import permisos as P
from model.carreras import Carrera
from model.roles import Role
from model.usuarios import Usuario
from repositories.database import get_session
from repositories.seed import CARRERAS_INICIALES, seed_carreras, seed_roles_y_permisos


@pytest.fixture
def db(monkeypatch):
    # La #14 lleva esta sesión y los usuarios por rol al conftest; mientras tanto, local.
    engine = create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
    SQLModel.metadata.create_all(engine)
    with Session(engine) as sesion:
        seed_roles_y_permisos(sesion)
        seed_carreras(sesion)
        monkeypatch.setitem(app.dependency_overrides, get_session, lambda: sesion)
        yield sesion
    engine.dispose()


def headers_de(db: Session, rol: str) -> dict[str, str]:
    email = f"{rol.lower()}@example.org"
    usuario = Usuario(nombre="Ana", apellido="Paz", email=email, password_hash="hash", telefono="123",
                      carrera_id=db.exec(select(Carrera)).first().id, legajo="001")
    usuario.roles = [db.exec(select(Role).where(Role.name == rol)).one()]
    db.add(usuario)
    db.commit()
    return {"Authorization": f"Bearer {get_jwt_service().create_access_token({'sub': email})}"}


def id_de(db: Session, nombre: str) -> int:
    return db.exec(select(Carrera).where(Carrera.nombre == nombre)).one().id


def test_listar_carreras_es_publico_y_ordenado(client, db):
    respuesta = client.get("/carreras")
    assert respuesta.status_code == 200
    assert [c["nombre"] for c in respuesta.json()] == sorted(CARRERAS_INICIALES)
    assert set(respuesta.json()[0]) == {"id", "nombre"}


def test_seed_de_carreras_es_idempotente(db):
    seed_carreras(db)
    assert len(db.exec(select(Carrera)).all()) == len(CARRERAS_INICIALES)
    # Si el ADMIN borró una, reiniciar la API no la vuelve a crear.
    db.delete(db.get(Carrera, id_de(db, "Arquitectura")))
    db.commit()
    seed_carreras(db)
    assert len(db.exec(select(Carrera)).all()) == len(CARRERAS_INICIALES) - 1


@pytest.mark.parametrize(
    ("metodo", "ruta"),
    [("post", "/carreras"), ("patch", "/carreras/1"), ("delete", "/carreras/1")],
)
def test_escritura_sin_token_devuelve_401(client, db, metodo, ruta):
    respuesta = client.request(metodo, ruta, json={"nombre": "Química"})
    assert respuesta.status_code == 401


@pytest.mark.parametrize("rol", [P.CLIENTE, P.PROPIETARIO])
@pytest.mark.parametrize(
    ("metodo", "ruta"),
    [("post", "/carreras"), ("patch", "/carreras/1"), ("delete", "/carreras/1")],
)
def test_escritura_sin_permiso_devuelve_403(client, db, rol, metodo, ruta):
    respuesta = client.request(metodo, ruta, json={"nombre": "Química"}, headers=headers_de(db, rol))
    assert respuesta.status_code == 403


def test_admin_crea_edita_y_borra(client, db):
    admin = headers_de(db, P.ADMIN)

    creada = client.post("/carreras", json={"nombre": "  Química "}, headers=admin)
    assert creada.status_code == 201
    carrera_id = creada.json()["id"]
    assert db.get(Carrera, carrera_id).nombre == "Química"

    editada = client.patch(f"/carreras/{carrera_id}", json={"nombre": "Ingeniería Química"}, headers=admin)
    assert editada.status_code == 200
    assert editada.json() == {"id": carrera_id}
    db.expire_all()
    assert db.get(Carrera, carrera_id).nombre == "Ingeniería Química"

    borrada = client.delete(f"/carreras/{carrera_id}", headers=admin)
    assert borrada.status_code == 200
    assert borrada.json() == {"msg": "Carrera borrada"}
    assert db.get(Carrera, carrera_id) is None


def test_nombre_repetido_devuelve_409(client, db):
    admin = headers_de(db, P.ADMIN)
    assert client.post("/carreras", json={"nombre": "Electrónica"}, headers=admin).status_code == 409
    otra = id_de(db, "Mecánica")
    respuesta = client.patch(f"/carreras/{otra}", json={"nombre": "Electrónica"}, headers=admin)
    assert respuesta.status_code == 409
    assert respuesta.json() == {"detail": "Ya existe una carrera con ese nombre"}
    # Guardar el mismo nombre que ya tiene no es un conflicto.
    assert client.patch(f"/carreras/{otra}", json={"nombre": "Mecánica"}, headers=admin).status_code == 200


@pytest.mark.parametrize("nombre", ["", " ", "x" * 81])
def test_nombre_invalido_devuelve_422(client, db, nombre):
    respuesta = client.post("/carreras", json={"nombre": nombre}, headers=headers_de(db, P.ADMIN))
    assert respuesta.status_code == 422


@pytest.mark.parametrize("metodo", ["patch", "delete"])
def test_carrera_inexistente_devuelve_404(client, db, metodo):
    respuesta = client.request(metodo, "/carreras/999", json={"nombre": "Química"}, headers=headers_de(db, P.ADMIN))
    assert respuesta.status_code == 404
    assert respuesta.json() == {"detail": "Carrera no encontrada"}


def test_no_se_borra_una_carrera_con_usuarios(client, db):
    admin = headers_de(db, P.ADMIN)  # el ADMIN queda anotado en la primera carrera
    con_usuario = db.exec(select(Carrera)).first().id
    respuesta = client.delete(f"/carreras/{con_usuario}", headers=admin)
    assert respuesta.status_code == 409
    assert respuesta.json() == {"detail": "La carrera tiene usuarios asociados"}
    assert db.get(Carrera, con_usuario) is not None
