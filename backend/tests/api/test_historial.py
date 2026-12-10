from datetime import timedelta
from decimal import Decimal

import pytest

from model.alquileres import Alquiler
from tests.api.test_herramientas import datos, post_herramienta, preparar
from utils.fechas import fecha_de_hoy


@pytest.fixture
def publicar(client, admin, propietario):
    categoria_id, carreras = preparar(client, admin)

    def crear(nombre="Taladro") -> int:
        body = datos(categoria_id, carreras, nombre=nombre)  # $ 1500 por día, depósito $ 3000
        return post_herramienta(client, propietario, body).json()["id"]

    return crear


@pytest.fixture
def alquilar(client, session, propietario, cliente):
    """Alquila una herramienta un día y, si se pide, la devuelve con días de atraso."""

    def crear(herramienta_id: int, atraso: int | None = 0) -> int:
        hoy = str(fecha_de_hoy())
        body = {"herramienta_id": herramienta_id, "fecha_inicio": hoy, "fecha_fin": hoy}
        id_ = client.post("/alquileres", headers=cliente, json=body).json()["id"]
        if atraso is None:
            return id_  # queda SOLICITADO
        for accion in ("confirmar", "entregar"):
            client.post(f"/alquileres/{id_}/{accion}", headers=propietario).raise_for_status()
        alquiler = session.get(Alquiler, id_)
        alquiler.fecha_inicio = alquiler.fecha_fin = fecha_de_hoy() - timedelta(days=atraso)
        session.commit()
        client.post(f"/alquileres/{id_}/devolver", headers=propietario).raise_for_status()
        return id_

    return crear


def historial(client, headers, como, **params) -> dict:
    respuesta = client.get("/me/historial", headers=headers, params={"como": como, **params})
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


def test_ingresos_y_gastos_suman_costo_y_recargo(client, publicar, alquilar, propietario, cliente):
    taladro, sierra = publicar(), publicar("Sierra")
    a_tiempo, atrasado = alquilar(taladro), alquilar(sierra, atraso=3)  # 1500 y 1500 + 4500 de recargo
    alquilar(taladro, atraso=None)  # sin finalizar: no cuenta

    ingresos = historial(client, propietario, "propietario")
    assert (Decimal(ingresos["total"]), ingresos["cantidad"]) == (7500, 2)
    assert [a["id"] for a in ingresos["alquileres"]] == [atrasado, a_tiempo]
    assert ingresos["alquileres"][0]["herramienta"] == {"id": sierra, "nombre": "Sierra"}
    assert ingresos["alquileres"][0]["otra_parte"]["nombre"] == "cliente"
    assert Decimal(ingresos["alquileres"][0]["recargo"]) == 4500

    # Lo que gana uno es lo que gasta el otro.
    gastos = historial(client, cliente, "cliente")
    assert (Decimal(gastos["total"]), gastos["cantidad"]) == (7500, 2)
    assert gastos["alquileres"][0]["otra_parte"]["nombre"] == "prop"


def test_cada_uno_ve_solo_lo_suyo(client, publicar, alquilar, propietario, otro_propietario, cliente):
    alquilar(publicar())
    vacio = {"total": 0, "cantidad": 0, "alquileres": []}
    for headers, como in [(otro_propietario, "propietario"), (propietario, "cliente"), (cliente, "propietario")]:
        resultado = historial(client, headers, como)
        assert resultado | {"total": Decimal(resultado["total"])} == vacio


def test_el_total_no_depende_de_la_pagina(client, publicar, alquilar, propietario):
    herramienta_id = publicar()
    for _ in range(3):
        alquilar(herramienta_id)
    pagina = historial(client, propietario, "propietario", offset=2, limit=2)
    assert (Decimal(pagina["total"]), pagina["cantidad"], len(pagina["alquileres"])) == (4500, 3, 1)


def test_historial_de_una_herramienta_solo_para_su_duenio(
    client, publicar, alquilar, propietario, otro_propietario, cliente
):
    taladro, sierra = publicar(), publicar("Sierra")
    alquilar(taladro)
    alquilar(sierra)
    ruta = f"/herramientas/{taladro}/historial"
    propio = client.get(ruta, headers=propietario).json()
    assert (Decimal(propio["total"]), propio["cantidad"]) == (1500, 1)
    for headers, codigo in [({}, 401), (cliente, 403), (otro_propietario, 403)]:
        assert client.get(ruta, headers=headers).status_code == codigo
    assert client.get("/herramientas/999/historial", headers=propietario).status_code == 404


def test_parametros_y_token(client, cliente):
    assert client.get("/me/historial", params={"como": "cliente"}).status_code == 401
    for params in [{}, {"como": "admin"}, {"como": "cliente", "limit": 101}, {"como": "cliente", "offset": -1}]:
        assert client.get("/me/historial", headers=cliente, params=params).status_code == 422
