import os

# Antes de importar main: los tests nunca usan el .env real ni la base real.
# load_dotenv() no pisa variables que ya existen, así que estas mandan.
os.environ["DB_ENGINE"] = "sqlite"
os.environ["SQLITE_FILE"] = ":memory:"
os.environ["JWT_SECRET_KEY"] = "clave-solo-para-tests"
os.environ["CORS_ORIGIN"] = "http://localhost:5174"
os.environ["SEED_DEMO"] = "false"
os.environ["WEB_URL"] = "http://localhost:5174"  # el link del email de restablecimiento (#129)

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402
from sqlmodel import Session, SQLModel, create_engine, select  # noqa: E402

from main import app  # noqa: E402
from model import permisos as P  # noqa: E402
from model.carreras import Carrera  # noqa: E402
from model.roles import Role  # noqa: E402
from model.usuarios import EstadoUsuario, Usuario  # noqa: E402
from repositories.database import get_session  # noqa: E402
from repositories.seed import seed_carreras, seed_roles_y_permisos  # noqa: E402
from utils.hash import hash_password  # noqa: E402

# RF-01 pide 8 caracteres como mínimo.
PASSWORD = "123456789"

# Un usuario por caso que necesitan los tests: (email, rol, estado).
USUARIOS = {
    "admin": ("admin@email.com", P.ADMIN, EstadoUsuario.VALIDADO),
    "propietario": ("prop@email.com", P.PROPIETARIO, EstadoUsuario.VALIDADO),
    "otro_propietario": ("prop2@email.com", P.PROPIETARIO, EstadoUsuario.VALIDADO),  # 403 de propiedad (RNF-03)
    "cliente": ("cliente@email.com", P.CLIENTE, EstadoUsuario.VALIDADO),
    "otro_cliente": ("otro@email.com", P.CLIENTE, EstadoUsuario.VALIDADO),
    "pendiente": ("pendiente@email.com", P.CLIENTE, EstadoUsuario.PENDIENTE),  # RN-10
    "propietario_pendiente": ("prop.pendiente@email.com", P.PROPIETARIO, EstadoUsuario.PENDIENTE),  # RN-10
}


@pytest.fixture(name="session")
def session_fixture():
    engine = create_engine(
        "sqlite://",  # en memoria: cada test arranca con la base vacía
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,  # todas las conexiones ven la misma base
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()


@pytest.fixture(name="client")
def client_fixture(session: Session):
    app.dependency_overrides[get_session] = lambda: session
    # Sin `with`: no corre el lifespan, que crearía la base real y el seed.
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture(name="seed")
def seed_fixture(session: Session) -> None:
    seed_roles_y_permisos(session)
    seed_carreras(session)
    password_hash = hash_password(PASSWORD)  # si no se hashea, el login da siempre 401
    carrera_id = session.exec(select(Carrera)).first().id  # cualquiera del seed sirve
    for email, rol, estado in USUARIOS.values():
        usuario = Usuario(nombre=email.split("@")[0], apellido="Test", email=email, password_hash=password_hash,
                          telefono="1100000000", carrera_id=carrera_id, legajo="12345", estado=estado)
        usuario.roles = [session.exec(select(Role).where(Role.name == rol)).one()]
        session.add(usuario)
    session.commit()


def login(client: TestClient, email: str) -> dict[str, str]:
    # Login real, por la API: si falla, el test que usa la fixture falla acá.
    respuesta = client.post("/auth/login", json={"email": email, "password": PASSWORD})
    assert respuesta.status_code == 200, respuesta.text
    return {"Authorization": f"Bearer {respuesta.json()['token']}"}


@pytest.fixture(name="admin")
def admin_fixture(client, seed):
    return login(client, USUARIOS["admin"][0])


@pytest.fixture(name="propietario")
def propietario_fixture(client, seed):
    return login(client, USUARIOS["propietario"][0])


@pytest.fixture(name="otro_propietario")
def otro_propietario_fixture(client, seed):
    return login(client, USUARIOS["otro_propietario"][0])


@pytest.fixture(name="cliente")
def cliente_fixture(client, seed):
    return login(client, USUARIOS["cliente"][0])


@pytest.fixture(name="pendiente")
def pendiente_fixture(client, seed):
    return login(client, USUARIOS["pendiente"][0])


@pytest.fixture(name="propietario_pendiente")
def propietario_pendiente_fixture(client, seed):
    return login(client, USUARIOS["propietario_pendiente"][0])
