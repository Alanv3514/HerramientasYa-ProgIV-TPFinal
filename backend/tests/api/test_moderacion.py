import pytest

from services.errores import ReglaDeNegocioError
from services.moderacion import motivo_de_moderacion
from tests.api.test_herramientas import datos, post_herramienta, preparar


@pytest.fixture
def herramienta_id(client, admin, propietario) -> int:
    categoria_id, carreras = preparar(client, admin)
    return post_herramienta(client, propietario, datos(categoria_id, carreras)).json()["id"]


def moderar(client, headers, herramienta_id, **body):
    return client.patch(f"/herramientas/{herramienta_id}/moderacion", headers=headers, json=body)


def test_ocultar_la_saca_del_catalogo_pero_el_duenio_la_ve(client, admin, propietario, herramienta_id):
    oculta = moderar(client, admin, herramienta_id, oculta=True, motivo="  Fotos que no corresponden ")
    assert oculta.status_code == 200
    assert (oculta.json()["oculta"], oculta.json()["motivo_oculta"]) == (True, "Fotos que no corresponden")

    assert herramienta_id not in [h["id"] for h in client.get("/herramientas").json()]
    assert client.get(f"/herramientas/{herramienta_id}").status_code == 404
    assert client.get(f"/herramientas/{herramienta_id}", headers=propietario).status_code == 200
    mias = client.get("/me/herramientas", headers=propietario).json()
    assert mias[0]["motivo_oculta"] == "Fotos que no corresponden"


def test_mostrarla_de_nuevo_borra_el_motivo(client, admin, herramienta_id):
    moderar(client, admin, herramienta_id, oculta=True, motivo="Revisar").raise_for_status()
    mostrada = moderar(client, admin, herramienta_id, oculta=False, motivo="Queda")
    assert (mostrada.json()["oculta"], mostrada.json()["motivo_oculta"]) == (False, None)
    assert herramienta_id in [h["id"] for h in client.get("/herramientas").json()]


@pytest.mark.parametrize("motivo", [None, "", "   "])
def test_ocultar_sin_motivo_devuelve_400(client, admin, herramienta_id, motivo):
    respuesta = moderar(client, admin, herramienta_id, oculta=True, motivo=motivo)
    assert respuesta.status_code == 400
    assert respuesta.json() == {"detail": "Indicá el motivo para ocultar la publicación"}


def test_solo_el_admin_modera(client, propietario, cliente, herramienta_id):
    assert moderar(client, {}, herramienta_id, oculta=True, motivo="x").status_code == 401
    for headers in (propietario, cliente):  # ni siquiera el dueño
        assert moderar(client, headers, herramienta_id, oculta=True, motivo="x").status_code == 403
        assert client.get("/moderacion/herramientas", headers=headers).status_code == 403


def test_listado_para_moderar_incluye_las_ocultas(client, admin, herramienta_id):
    moderar(client, admin, herramienta_id, oculta=True, motivo="Revisar").raise_for_status()
    todas = client.get("/moderacion/herramientas", headers=admin).json()
    assert todas[0]["id"] == herramienta_id
    assert set(todas[0]["propietario"]) == {"id", "nombre", "apellido"}  # sin email ni teléfono
    assert client.get("/moderacion/herramientas", headers=admin, params={"oculta": False}).json() == []
    assert len(client.get("/moderacion/herramientas", headers=admin, params={"q": "taladro"}).json()) == 1


def test_moderar_una_inexistente_devuelve_404(client, admin, seed):
    assert moderar(client, admin, 999, oculta=True, motivo="x").status_code == 404


def test_el_motivo_es_obligatorio_solo_para_ocultar():
    assert motivo_de_moderacion(False, "algo") is None
    assert motivo_de_moderacion(True, "Spam") == "Spam"
    with pytest.raises(ReglaDeNegocioError):
        motivo_de_moderacion(True, None)
