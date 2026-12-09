import os

from sqlmodel import Session, SQLModel, create_engine

# Registra las tablas antes de create_all.
from model import (  # noqa: F401
    alquileres,
    calificaciones,
    carreras,
    categorias,
    constancias,
    herramientas,
    restablecimientos,
    usuarios,
)
from repositories.seed import seed_carreras, seed_roles_y_permisos


def url_con_psycopg(url: str) -> str:
    # Neon y Vercel entregan "postgresql://...". Sin driver explícito SQLAlchemy busca psycopg2,
    # que no instalamos: usamos psycopg (v3), el de requirements.txt.
    for esquema in ("postgresql://", "postgres://"):
        if url.startswith(esquema):
            return "postgresql+psycopg://" + url.removeprefix(esquema)
    return url


# DB_ENGINE selecciona la base al iniciar: "sqlite" (por defecto) o "postgresql".
DB_ENGINE = os.getenv("DB_ENGINE", "sqlite").lower()

if DB_ENGINE == "sqlite":
    sqlite_file_name = os.getenv("SQLITE_FILE", "database.db")
    database_url = f"sqlite:///{sqlite_file_name}"
    engine = create_engine(database_url, connect_args={"check_same_thread": False})
elif DB_ENGINE in ("postgresql", "postgres"):
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DB_ENGINE=postgresql requires DATABASE_URL to be set")
    engine = create_engine(url_con_psycopg(database_url), pool_pre_ping=True)
else:
    raise RuntimeError(f"Unsupported DB_ENGINE: {DB_ENGINE!r} (use 'sqlite' or 'postgresql')")


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        seed_roles_y_permisos(session)
        seed_carreras(session)


def get_session():
    with Session(engine) as session:
        yield session
