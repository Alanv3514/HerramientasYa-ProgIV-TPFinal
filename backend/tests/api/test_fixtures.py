import pytest

from dependencies import get_jwt_service
from tests.conftest import USUARIOS


# Cada fixture de headers hace un login real; este test demuestra que el token
# es del usuario correcto y que la API lo acepta (nunca responde 401).
# Cuando exista GET /me (#13), conviene probar el token contra esa ruta.
@pytest.mark.parametrize(
    ("fixture", "esperado"),
    [("admin", 404), ("propietario", 403), ("otro_propietario", 403), ("cliente", 403), ("pendiente", 403)],
)
def test_el_login_de_cada_fixture_funciona(request, client, fixture, esperado):
    headers = request.getfixturevalue(fixture)

    token = headers["Authorization"].removeprefix("Bearer ")
    assert get_jwt_service().decode_token(token)["sub"] == USUARIOS[fixture][0]

    # Ruta protegida de ADMIN sobre una carrera que no existe: el ADMIN pasa el permiso
    # y recibe 404; el resto se queda en el 403 del permiso.
    respuesta = client.patch("/carreras/999", json={"nombre": "Química"}, headers=headers)
    assert respuesta.status_code == esperado
