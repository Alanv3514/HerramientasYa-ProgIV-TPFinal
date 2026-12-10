
import pytest

from model import permisos as P
from model.alquileres import Alquiler, EstadoAlquiler
from model.calificaciones import Calificacion
from services.calificaciones import a_quien_califica
from tests.api.test_herramientas import datos, post_herramienta, preparar
from utils.fechas import fecha_de_hoy


@pytest.fixture
def alquilar(client, admin, propietario, cliente):
    """Devuelve una función que crea un alquiler y lo lleva hasta la acción pedida."""
    categoria_id, carreras = preparar(client, admin)
    herramienta_id = post_herramienta(client, propietario, datos(categoria_id, carreras)).json()["id"]

    def crear(*acciones) -> str:
        hoy = str(fecha_de_hoy())
        body = {"herramienta_id": herramienta_id, "fecha_inicio": hoy, "fecha_fin": hoy}
        ruta = f"/alquileres/{client.post('/alquileres', headers=cliente, json=body).json()['id']}"
        for accion in acciones:
            assert client.post(f"{ruta}/{accion}", headers=propietario).is_success
        return f"{ruta}/calificaciones"

    return crear


FINALIZAR = ("confirmar", "entregar", "devolver")


def mi_id(client, headers) -> int:
    return client.get("/me", headers=headers).json()["id"]


def test_cada_parte_califica_a_la_otra(client, session, alquilar, propietario, cliente):
    ruta = alquilar(*FINALIZAR)
    ids = {"propietario": mi_id(client, propietario), "cliente": mi_id(client, cliente)}

    del_cliente = client.post(ruta, headers=cliente, json={"puntaje": 5, "comentario": "  Impecable "})
    del_propietario = client.post(ruta, headers=propietario, json={"puntaje": 3, "comentario": " "})
    assert (del_cliente.status_code, del_propietario.status_code) == (201, 201)

    una = session.get(Calificacion, del_cliente.json()["id"])
    assert (una.calificado_id, una.rol_calificado, una.comentario) == (ids["propietario"], P.PROPIETARIO, "Impecable")
    otra = session.get(Calificacion, del_propietario.json()["id"])
    assert (otra.calificado_id, otra.rol_calificado, otra.comentario) == (ids["cliente"], P.CLIENTE, None)


def test_calificar_dos_veces_devuelve_409(client, alquilar, cliente, propietario):
    ruta = alquilar(*FINALIZAR)
    assert client.post(ruta, headers=cliente, json={"puntaje": 5}).status_code == 201
    repetida = client.post(ruta, headers=cliente, json={"puntaje": 1})
    assert repetida.status_code == 409
    assert repetida.json() == {"detail": "Ya calificaste este alquiler"}
    # La segunda no reemplazó a la primera.
    reputacion = client.get(f"/usuarios/{mi_id(client, propietario)}/reputacion").json()
    assert reputacion["como_propietario"] == {"promedio": 5.0, "cantidad": 1}


def test_el_listado_dice_si_ya_califique(client, alquilar, cliente, propietario):
    def calificado(headers, como):
        return [a["calificado"] for a in client.get("/alquileres", headers=headers, params={"como": como}).json()]

    ruta = alquilar(*FINALIZAR)
    assert calificado(cliente, "cliente") == [False]
    client.post(ruta, headers=cliente, json={"puntaje": 5}).raise_for_status()
    assert calificado(cliente, "cliente") == [True]
    assert calificado(propietario, "propietario") == [False]  # el propietario todavía puede calificar


@pytest.mark.parametrize("acciones", [(), ("confirmar",), ("confirmar", "entregar"), ("rechazar",)])
def test_solo_se_califica_un_alquiler_finalizado(client, alquilar, cliente, acciones):
    respuesta = client.post(alquilar(*acciones), headers=cliente, json={"puntaje": 5})
    assert respuesta.status_code == 400
    assert respuesta.json() == {"detail": "Solo se puede calificar un alquiler finalizado"}


def test_quien_no_es_parte_no_califica(client, alquilar, admin, otro_propietario):
    ruta = alquilar(*FINALIZAR)
    assert client.post(ruta, json={"puntaje": 5}).status_code == 401
    assert client.post(ruta, headers=admin, json={"puntaje": 5}).status_code == 403  # sin el permiso
    ajeno = client.post(ruta, headers=otro_propietario, json={"puntaje": 5})  # con el permiso, pero ajeno (RNF-03)
    assert ajeno.status_code == 403
    assert ajeno.json() == {"detail": "Solo las partes del alquiler pueden calificar"}


@pytest.mark.parametrize("body", [{}, {"puntaje": 0}, {"puntaje": 6}, {"puntaje": 5, "comentario": "x" * 501}])
def test_calificacion_invalida_devuelve_422(client, alquilar, cliente, body):
    assert client.post(alquilar(*FINALIZAR), headers=cliente, json=body).status_code == 422


def test_alquiler_inexistente_devuelve_404(client, cliente):
    assert client.post("/alquileres/999/calificaciones", headers=cliente, json={"puntaje": 5}).status_code == 404


def test_reputacion_promedia_por_rol_y_trae_las_ultimas_cinco(client, alquilar, cliente, propietario):
    for puntaje in (1, 5, 5, 4, 4, 4):
        ruta = alquilar(*FINALIZAR)
        assert client.post(ruta, headers=cliente, json={"puntaje": puntaje}).status_code == 201

    # Pública: sin token.
    reputacion = client.get(f"/usuarios/{mi_id(client, propietario)}/reputacion").json()
    assert reputacion["como_propietario"] == {"promedio": 3.8, "cantidad": 6}  # 23 / 6 = 3,83
    assert reputacion["como_cliente"] == {"promedio": None, "cantidad": 0}
    assert [r["puntaje"] for r in reputacion["resenas"]] == [4, 4, 4, 5, 5]  # de la más nueva a la más vieja
    assert set(reputacion["resenas"][0]) == {"puntaje", "comentario", "fecha", "rol_calificado", "autor"}
    assert reputacion["resenas"][0]["autor"] == "cliente"
    assert set(reputacion["usuario"]) == {"id", "nombre", "apellido"}  # #36: sin email ni teléfono


def test_reputacion_de_un_usuario_inexistente_devuelve_404(client, seed):
    assert client.get("/usuarios/999/reputacion").status_code == 404


def test_el_rol_calificado_se_deduce_de_quien_califica():
    # RN-09 y RF-20 como función pura, sin base de datos.
    alquiler = Alquiler(cliente_id=1, estado=EstadoAlquiler.FINALIZADO)
    assert a_quien_califica(alquiler, propietario_id=2, autor_id=1) == (2, P.PROPIETARIO)
    assert a_quien_califica(alquiler, propietario_id=2, autor_id=2) == (1, P.CLIENTE)
