import pytest


@pytest.mark.parametrize(
    ("metodo", "ruta"),
    [
        ("post", "/alquileres"),
        ("post", "/alquileres/{alquiler_id}/devolver"),
        ("get", "/alquileres/{alquiler_id}"),
        ("post", "/alquileres/{alquiler_id}/confirmar"),
        ("post", "/alquileres/{alquiler_id}/rechazar"),
        ("post", "/alquileres/{alquiler_id}/entregar"),
        ("post", "/alquileres/{alquiler_id}/cancelar"),
    ],
)
def test_swagger_permite_enviar_token(client, metodo, ruta):
    esquema = client.get("/openapi.json").json()
    assert {"HTTPBearer": []} in esquema["paths"][ruta][metodo]["security"]
