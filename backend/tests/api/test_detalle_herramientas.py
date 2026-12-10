from decimal import Decimal

from sqlmodel import Session, select

from model.herramientas import Conservacion, Herramienta
from model.usuarios import Usuario
from tests.api.test_herramientas import post_herramienta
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


def publicar(client, propietario, categoria_id: int, carreras: list[int], **cambios) -> int:
    respuesta = post_herramienta(client, propietario, datos(categoria_id, carreras, **cambios))
    assert respuesta.status_code == 201, respuesta.text
    return respuesta.json()["id"]


def ocultar(session: Session, herramienta_id: int, motivo: str = "No corresponde") -> None:
    herramienta = session.get(Herramienta, herramienta_id)
    herramienta.oculta = True
    herramienta.motivo_oculta = motivo
    session.commit()


def test_detalle_publico_incluye_relaciones_sin_datos_privados(client, admin, propietario):
    categoria_id, carreras = preparar(client, admin)
    herramienta_id = publicar(client, propietario, categoria_id, carreras)

    respuesta = client.get(f"/herramientas/{herramienta_id}")
    assert respuesta.status_code == 200
    item = respuesta.json()
    assert item["nombre"] == "Taladro percutor"
    assert item["categoria"] == {"id": categoria_id, "nombre": "Eléctricas"}
    assert {c["id"] for c in item["carreras"]} == set(carreras)
    assert item["propietario"]["nombre"] == "prop"
    assert "email" not in item["propietario"]
    assert "telefono" not in item["propietario"]


def test_detalle_inexistente_devuelve_404(client, seed):
    respuesta = client.get("/herramientas/999")
    assert respuesta.status_code == 404
    assert respuesta.json() == {"detail": "Herramienta no encontrada"}


def test_detalle_con_token_invalido_se_ve_como_anonimo(client, admin, propietario):
    categoria_id, carreras = preparar(client, admin)
    herramienta_id = publicar(client, propietario, categoria_id, carreras)

    respuesta = client.get(
        f"/herramientas/{herramienta_id}", headers={"Authorization": "Bearer no-es-un-token"}
    )
    assert respuesta.status_code == 200


def test_detalle_oculta_solo_la_ve_el_duenio(client, session, admin, propietario, otro_propietario):
    categoria_id, carreras = preparar(client, admin)
    herramienta_id = publicar(client, propietario, categoria_id, carreras)
    ocultar(session, herramienta_id)

    assert client.get(f"/herramientas/{herramienta_id}").status_code == 404
    assert client.get(f"/herramientas/{herramienta_id}", headers=otro_propietario).status_code == 404
    assert client.get(f"/herramientas/{herramienta_id}", headers=propietario).status_code == 200


def test_detalle_inactiva_se_ve_por_id(client, admin, propietario):
    categoria_id, carreras = preparar(client, admin)
    herramienta_id = publicar(client, propietario, categoria_id, carreras)
    cambios = datos(categoria_id, carreras, estado="INACTIVA")
    assert client.patch(f"/herramientas/{herramienta_id}", json=cambios, headers=propietario).status_code == 200

    respuesta = client.get(f"/herramientas/{herramienta_id}")
    assert respuesta.status_code == 200
    assert respuesta.json()["id"] == herramienta_id


def test_mis_herramientas_sin_token_devuelve_401(client, seed):
    assert client.get("/me/herramientas").status_code == 401


def test_mis_herramientas_cliente_devuelve_403(client, cliente):
    respuesta = client.get("/me/herramientas", headers=cliente)
    assert respuesta.status_code == 403


def test_mis_herramientas_pendiente_devuelve_403(client, propietario_pendiente):
    respuesta = client.get("/me/herramientas", headers=propietario_pendiente)
    assert respuesta.status_code == 403
    assert respuesta.json() == {"detail": "Tu cuenta no está habilitada para esta acción"}


def test_mis_herramientas_incluye_inactivas_y_ocultas_con_motivo(
    client, session, admin, propietario, otro_propietario
):
    categoria_id, carreras = preparar(client, admin)
    activa = publicar(client, propietario, categoria_id, carreras, nombre="Activa")
    inactiva = publicar(client, propietario, categoria_id, carreras, nombre="Inactiva")
    oculta = publicar(client, propietario, categoria_id, carreras, nombre="Oculta")
    ajena = publicar(client, otro_propietario, categoria_id, carreras, nombre="Ajena")

    cambios = datos(categoria_id, carreras, nombre="Inactiva", estado="INACTIVA")
    assert client.patch(f"/herramientas/{inactiva}", json=cambios, headers=propietario).status_code == 200
    ocultar(session, oculta)

    respuesta = client.get("/me/herramientas", headers=propietario)
    assert respuesta.status_code == 200
    items = {item["id"]: item for item in respuesta.json()}
    assert set(items) == {activa, inactiva, oculta}
    assert ajena not in items
    assert items[activa]["estado"] == "ACTIVA"
    assert items[activa]["oculta"] is False
    assert items[activa]["motivo_oculta"] is None
    assert items[inactiva]["estado"] == "INACTIVA"
    assert items[oculta]["oculta"] is True
    assert items[oculta]["motivo_oculta"] == "No corresponde"
    assert "propietario" not in items[activa]


def test_mis_herramientas_pagina(client, session, admin, propietario):
    categoria_id, _ = preparar(client, admin)
    propietario_id = session.exec(
        select(Usuario).where(Usuario.email == USUARIOS["propietario"][0])
    ).one().id
    session.add_all(
        [
            Herramienta(
                nombre=f"Herramienta {i}",
                descripcion="Para paginar",
                conservacion=Conservacion.BUENA,
                precio_dia=Decimal("100.00"),
                deposito=Decimal("0.00"),
                categoria_id=categoria_id,
                propietario_id=propietario_id,
            )
            for i in range(25)
        ]
    )
    session.commit()

    assert len(client.get("/me/herramientas", headers=propietario).json()) == 20
    assert len(client.get("/me/herramientas?limit=100", headers=propietario).json()) == 25
    assert len(client.get("/me/herramientas?offset=20", headers=propietario).json()) == 5
    assert client.get("/me/herramientas?limit=101", headers=propietario).status_code == 422
    assert client.get("/me/herramientas?offset=-1", headers=propietario).status_code == 422
    assert client.get("/me/herramientas?limit=-1", headers=propietario).status_code == 422
