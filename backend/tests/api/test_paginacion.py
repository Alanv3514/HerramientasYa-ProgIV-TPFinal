import pytest


# Un valor negativo es un error del pedido (422). Sin el mínimo, PostgreSQL responde 500; SQLite lo tolera.
@pytest.mark.parametrize("ruta", ["/carreras", "/categorias", "/herramientas"])
@pytest.mark.parametrize("params", [{"offset": -1}, {"limit": -1}, {"limit": 0}, {"limit": 101}])
def test_paginacion_invalida_devuelve_422(client, seed, ruta, params):
    assert client.get(ruta, params=params).status_code == 422
    assert client.get(ruta, params={"offset": 0, "limit": 1}).status_code == 200


@pytest.mark.parametrize(
    "ruta",
    [
        "/carreras",
        "/categorias",
        "/herramientas",
        "/me/herramientas",
        "/usuarios",
        "/alquileres",
        "/me/historial",
        "/herramientas/{herramienta_id}/historial",
    ],
)
def test_contrato_de_listados(client, ruta):
    parametros = client.get("/openapi.json").json()["paths"][ruta]["get"]["parameters"]
    esquema = {p["name"]: p["schema"] for p in parametros}
    assert esquema["limit"]["default"] == 20
    assert (esquema["limit"]["minimum"], esquema["limit"]["maximum"]) == (1, 100)
    assert esquema["offset"]["minimum"] == esquema["offset"]["default"] == 0
