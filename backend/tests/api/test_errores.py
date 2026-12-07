import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from main import app
from services.errores import (
    ConflictoError,
    CuentaNoHabilitadaError,
    NoEncontradoError,
    NoEsDuenioError,
    ReglaDeNegocioError,
)

# Ruta solo de prueba: lanza el error que se le pida, como lo haría un servicio.
app_errores = FastAPI(exception_handlers=app.exception_handlers.copy())


@app_errores.get("/_test/error/{nombre}", include_in_schema=False)
def lanzar_error(nombre: str):
    clases = {
        "regla": ReglaDeNegocioError,
        "duenio": NoEsDuenioError,
        "cuenta": CuentaNoHabilitadaError,
        "conflicto": ConflictoError,
        "noencontrado": NoEncontradoError,
    }
    raise clases[nombre]("Mensaje para el usuario")


@pytest.mark.parametrize(
    "nombre, codigo",
    [("regla", 400), ("duenio", 403), ("cuenta", 403), ("conflicto", 409), ("noencontrado", 404)],
)
def test_error_del_dominio_se_traduce_a_su_codigo(nombre: str, codigo: int):
    response = TestClient(app_errores).get(f"/_test/error/{nombre}")

    assert response.status_code == codigo
    assert response.json() == {"detail": "Mensaje para el usuario"}
