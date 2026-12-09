from contextlib import asynccontextmanager

from dotenv import load_dotenv

# Antes de importar la base: database.py lee DB_ENGINE y DATABASE_URL con os.getenv al importarse.
# load_dotenv() busca el .env hacia arriba, así que encuentra el de la raíz del repo.
load_dotenv()

from fastapi import Depends, FastAPI, Request  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from fastapi.responses import JSONResponse  # noqa: E402
from sqlmodel import Session  # noqa: E402

from api import (  # noqa: E402
    administracion,
    alquileres,
    calificaciones,
    carreras,
    categorias,
    constancias,
    fotos,
    health,
    herramientas,
    historial,
    login,
    moderacion,
    perfil,
    registro,
    restablecimientos,
)
from api.middlewares.auth import JWTAuthMW  # noqa: E402
from api.transiciones import router as transiciones_router  # noqa: E402
from config import get_settings  # noqa: E402
from repositories.database import create_db_and_tables, engine  # noqa: E402
from repositories.seed import seed_admin  # noqa: E402
from seed_demo import cargar_demo  # noqa: E402
from services.errores import (  # noqa: E402
    ConflictoError,
    CuentaNoHabilitadaError,
    ErrorDeDominio,
    NoEncontradoError,
    NoEsDuenioError,
    ReglaDeNegocioError,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Al iniciar crea las tablas que falten. Los tests usan TestClient(app) sin `with`, así que no corre.
    create_db_and_tables()
    with Session(engine) as session:
        # #132: sin un ADMIN nadie valida usuarios. Sale de ADMIN_EMAIL y ADMIN_PASSWORD del .env.
        password = settings.admin_password.get_secret_value() if settings.admin_password else None
        seed_admin(session, settings.admin_email, password)
    if settings.seed_demo:
        with Session(engine) as session:
            cargar_demo(session)
    yield


settings = get_settings()  # si falta JWT_SECRET_KEY, la API no arranca (RNF-02)
app = FastAPI(title="Herramientas Ya", lifespan=lifespan, dependencies=[Depends(JWTAuthMW().check_jwt)])

# RNF-05: solo el frontend puede llamar a la API desde el navegador.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.cors_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Total-Count"],  # #84: sin esto, el frontend no puede leer el total
)

# Cada error del dominio se traduce a su código HTTP, con el formato {"detail": "..."} de FastAPI.
CODIGOS: dict[type[ErrorDeDominio], int] = {
    ReglaDeNegocioError: 400,
    NoEsDuenioError: 403,
    CuentaNoHabilitadaError: 403,
    ConflictoError: 409,
    NoEncontradoError: 404,
}

for clase, codigo in CODIGOS.items():
    # El default congela el código de cada vuelta del for.
    async def handler(request: Request, exc: Exception, codigo: int = codigo) -> JSONResponse:
        return JSONResponse(status_code=codigo, content={"detail": str(exc)})

    app.add_exception_handler(clase, handler)

app.include_router(transiciones_router)
app.include_router(health.router)
app.include_router(login.router)
app.include_router(registro.router)
app.include_router(carreras.router)
app.include_router(categorias.router)
app.include_router(herramientas.router)
app.include_router(perfil.router)
app.include_router(alquileres.router)
app.include_router(administracion.router)
app.include_router(calificaciones.router)
app.include_router(historial.router)
app.include_router(moderacion.router)
app.include_router(fotos.router)
app.include_router(constancias.router)
app.include_router(restablecimientos.router)
