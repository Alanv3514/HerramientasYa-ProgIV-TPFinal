from datetime import timedelta

from tests.api.test_catalogo import preparar, publicar
from tests.api.test_disponibilidad import HOY, alquilar


def total(respuesta) -> int:
    assert respuesta.status_code == 200, respuesta.text
    return int(respuesta.headers["X-Total-Count"])


def test_el_total_cuenta_con_los_filtros_y_no_cambia_con_la_pagina(client, admin, propietario):
    categoria_id, carreras = preparar(client, admin)
    for i in range(5):
        publicar(client, propietario, categoria_id, carreras, nombre=f"Taladro {i}", precio_dia="100.00")
    publicar(client, propietario, categoria_id, carreras, nombre="Taladro caro", precio_dia="900.00")
    publicar(client, propietario, categoria_id, carreras, nombre="Sierra", descripcion="Circular")

    assert total(client.get("/herramientas")) == 7
    filtros = {"q": "taladro", "categoria": categoria_id, "carrera": carreras[0], "max": "200"}
    for pagina in ({}, {"limit": 2}, {"offset": 4, "limit": 2}, {"offset": 50}):
        respuesta = client.get("/herramientas", params=filtros | pagina)
        assert total(respuesta) == 5  # el total es el de todos los resultados, no el de la página
    assert len(client.get("/herramientas", params=filtros | {"offset": 4, "limit": 2}).json()) == 1


def test_el_total_respeta_la_disponibilidad(client, session, admin, propietario):
    categoria_id, carreras = preparar(client, admin)
    ocupada = publicar(client, propietario, categoria_id, carreras, nombre="Ocupada")
    publicar(client, propietario, categoria_id, carreras, nombre="Libre")
    alquilar(session, ocupada, HOY + timedelta(days=1), HOY + timedelta(days=3))

    rango = {"desde": str(HOY + timedelta(days=2)), "hasta": str(HOY + timedelta(days=4))}
    assert total(client.get("/herramientas", params=rango)) == 1


def test_el_catalogo_vacio_tiene_total_cero(client, seed):
    assert total(client.get("/herramientas")) == 0


def test_cors_deja_leer_el_total(client, seed):
    # Sin expose_headers, el navegador esconde el encabezado al frontend aunque llegue.
    respuesta = client.get("/herramientas", headers={"Origin": "http://localhost:5174"})
    assert "x-total-count" in respuesta.headers["access-control-expose-headers"].lower()
