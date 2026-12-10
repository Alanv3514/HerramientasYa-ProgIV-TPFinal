from datetime import UTC, date, datetime

import pytest

from model.alquileres import Alquiler
from tests.api.test_herramientas import datos, post_herramienta, preparar
from utils import fechas

HOY = date(2026, 12, 4)


@pytest.fixture
def a_las_21_30(monkeypatch):
    """Congela el reloj el 4/12 a las 21:30 de Argentina: en UTC ya es 5/12."""

    class Reloj(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2026, 12, 5, 0, 30, tzinfo=UTC).astimezone(tz)

    monkeypatch.setattr(fechas, "datetime", Reloj)


def test_hoy_es_el_dia_de_argentina(a_las_21_30):
    assert fechas.fecha_de_hoy() == HOY


def test_de_noche_se_puede_pedir_para_hoy_y_devolver_sin_recargo(
    a_las_21_30, client, session, admin, propietario, cliente
):
    categoria_id, carreras = preparar(client, admin)
    publicada = post_herramienta(client, propietario, datos(categoria_id, carreras)).json()["id"]
    body = {"herramienta_id": publicada, "fecha_inicio": str(HOY), "fecha_fin": str(HOY)}

    pedido = client.post("/alquileres", headers=cliente, json=body)
    assert pedido.status_code == 201, pedido.text  # RN-03: hoy no es una fecha pasada

    ruta = f"/alquileres/{pedido.json()['id']}"
    client.post(f"{ruta}/confirmar", headers=propietario).raise_for_status()
    # RF-14: hoy todavía figura como ocupado en el detalle.
    assert str(HOY) in client.get(f"/herramientas/{publicada}").text

    client.post(f"{ruta}/entregar", headers=propietario).raise_for_status()
    devolucion = client.post(f"{ruta}/devolver", headers=propietario).json()
    assert devolucion["dias_atraso"] == 0  # RN-07: se devolvió en término
    assert session.get(Alquiler, pedido.json()["id"]).fecha_devolucion == HOY
