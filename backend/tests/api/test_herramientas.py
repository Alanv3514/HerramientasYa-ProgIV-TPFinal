from decimal import Decimal

import pytest
from sqlmodel import Session, select

from model.herramientas import EstadoHerramienta, Herramienta
from model.usuarios import Usuario
from tests.conftest import USUARIOS


def preparar(client, admin) -> tuple[int, list[int]]:
    categoria = client.post("/categorias", json={"nombre": "Eléctricas"}, headers=admin)
    assert categoria.status_code == 201, categoria.text
    carreras = [c["id"] for c in client.get("/carreras").json()[:2]]
    return categoria.json()["id"], carreras


def datos(categoria_id: int, carreras: list[int], **cambios) -> dict:
    base = {
        "nombre": "Taladro percutor",
        "descripcion": "Taladro de 750 W con maletín",
        "materias": "Electrónica I",
        "conservacion": "MUY_BUENA",
        "precio_dia": "1500.00",
        "deposito": "3000.00",
        "categoria_id": categoria_id,
        "carreras": carreras,
    }
    base.update(cambios)
    return base


def test_propietario_publica_herramienta(client, session: Session, admin, propietario):
    categoria_id, carreras = preparar(client, admin)
    respuesta = client.post("/herramientas", json=datos(categoria_id, carreras), headers=propietario)
    assert respuesta.status_code == 201
    herramienta_id = respuesta.json()["id"]

    session.expire_all()
    herramienta = session.get(Herramienta, herramienta_id)
    propietario_id = session.exec(select(Usuario).where(Usuario.email == USUARIOS["propietario"][0])).one().id
    assert herramienta.nombre == "Taladro percutor"
    assert herramienta.estado == EstadoHerramienta.ACTIVA
    assert herramienta.precio_dia == Decimal("1500.00")
    assert herramienta.propietario_id == propietario_id
    assert {carrera.id for carrera in herramienta.carreras} == set(carreras)


@pytest.mark.parametrize(
    ("metodo", "ruta"),
    [("post", "/herramientas"), ("patch", "/herramientas/1")],
)
def test_escritura_sin_token_devuelve_401(client, seed, metodo, ruta):
    respuesta = client.request(metodo, ruta, json=datos(1, [1]))
    assert respuesta.status_code == 401


@pytest.mark.parametrize(
    ("metodo", "ruta"),
    [("post", "/herramientas"), ("patch", "/herramientas/1")],
)
def test_cliente_sin_permiso_devuelve_403(client, cliente, metodo, ruta):
    respuesta = client.request(metodo, ruta, json=datos(1, [1]), headers=cliente)
    assert respuesta.status_code == 403


@pytest.mark.parametrize(
    ("metodo", "ruta"),
    [("post", "/herramientas"), ("patch", "/herramientas/1")],
)
def test_propietario_pendiente_devuelve_403(client, propietario_pendiente, metodo, ruta):
    respuesta = client.request(metodo, ruta, json=datos(1, [1]), headers=propietario_pendiente)
    assert respuesta.status_code == 403
    assert respuesta.json() == {"detail": "Tu cuenta no está habilitada para esta acción"}


def test_otro_propietario_no_edita_devuelve_403(client, admin, propietario, otro_propietario):
    categoria_id, carreras = preparar(client, admin)
    creada = client.post("/herramientas", json=datos(categoria_id, carreras), headers=propietario)
    herramienta_id = creada.json()["id"]

    respuesta = client.patch(
        f"/herramientas/{herramienta_id}", json=datos(categoria_id, carreras), headers=otro_propietario
    )
    assert respuesta.status_code == 403
    assert respuesta.json() == {"detail": "Solo el propietario puede editar esta herramienta"}


def test_propietario_edita_y_cambia_estado(client, session: Session, admin, propietario):
    categoria_id, carreras = preparar(client, admin)
    creada = client.post("/herramientas", json=datos(categoria_id, carreras), headers=propietario)
    herramienta_id = creada.json()["id"]

    cambios = datos(categoria_id, carreras, nombre="Taladro nuevo", precio_dia="2000.00", estado="INACTIVA")
    respuesta = client.patch(f"/herramientas/{herramienta_id}", json=cambios, headers=propietario)
    assert respuesta.status_code == 200
    assert respuesta.json() == {"id": herramienta_id}

    session.expire_all()
    herramienta = session.get(Herramienta, herramienta_id)
    assert herramienta.nombre == "Taladro nuevo"
    assert herramienta.precio_dia == Decimal("2000.00")
    assert herramienta.estado == EstadoHerramienta.INACTIVA


def test_editar_inexistente_devuelve_404(client, admin, propietario):
    categoria_id, carreras = preparar(client, admin)
    respuesta = client.patch("/herramientas/999", json=datos(categoria_id, carreras), headers=propietario)
    assert respuesta.status_code == 404
    assert respuesta.json() == {"detail": "Herramienta no encontrada"}


@pytest.mark.parametrize(
    "cambios",
    [
        {"precio_dia": "0"},
        {"precio_dia": "-10"},
        {"deposito": "-1"},
        {"conservacion": "ROTA"},
        {"carreras": []},
        {"nombre": " "},
    ],
)
def test_datos_invalidos_devuelven_422(client, admin, propietario, cambios):
    categoria_id, carreras = preparar(client, admin)
    payload = datos(categoria_id, carreras)
    payload.update(cambios)
    respuesta = client.post("/herramientas", json=payload, headers=propietario)
    assert respuesta.status_code == 422


def test_categoria_inexistente_devuelve_404(client, admin, propietario):
    _, carreras = preparar(client, admin)
    respuesta = client.post("/herramientas", json=datos(999, carreras), headers=propietario)
    assert respuesta.status_code == 404
    assert respuesta.json() == {"detail": "La categoría indicada no existe"}


def test_carrera_inexistente_devuelve_404(client, admin, propietario):
    categoria_id, _ = preparar(client, admin)
    respuesta = client.post("/herramientas", json=datos(categoria_id, [999]), headers=propietario)
    assert respuesta.status_code == 404
    assert respuesta.json() == {"detail": "Alguna de las carreras indicadas no existe"}
