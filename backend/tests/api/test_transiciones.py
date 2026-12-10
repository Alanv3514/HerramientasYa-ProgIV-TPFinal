from datetime import timedelta
from decimal import Decimal

import pytest
from sqlmodel import select

from model.alquileres import Alquiler, HistorialEstadoAlquiler
from model.alquileres import EstadoAlquiler as E
from tests.api.test_herramientas import datos, post_herramienta, preparar
from utils.fechas import fecha_de_hoy


@pytest.fixture
def pedir(client, admin, propietario, cliente):
    categoria, carreras = preparar(client, admin)
    publicada = post_herramienta(client, propietario, datos(categoria, carreras))
    assert publicada.status_code == 201

    def solicitud(inicio=0, fin=2):
        hoy = fecha_de_hoy()
        r = client.post(
            "/alquileres",
            headers=cliente,
            json={
                "herramienta_id": publicada.json()["id"],
                "fecha_inicio": str(hoy + timedelta(days=inicio)),
                "fecha_fin": str(hoy + timedelta(days=fin)),
            },
        )
        assert r.status_code == 201, r.text
        return r.json()["id"]

    return solicitud


def test_confirmar_y_entregar(client, session, pedir, propietario):
    elegido, limital, posterior = pedir(), pedir(2, 3), pedir(3, 4)
    assert client.post(f"/alquileres/{elegido}/confirmar", headers=propietario).status_code == 204
    assert session.get(Alquiler, limital).estado == E.RECHAZADO
    assert session.get(Alquiler, posterior).estado == E.SOLICITADO
    assert client.post(f"/alquileres/{elegido}/entregar", headers=propietario).status_code == 204
    actor = client.get("/me", headers=propietario).json()["id"]
    for clave, esperados in [
        (elegido, [(E.SOLICITADO, E.CONFIRMADO), (E.CONFIRMADO, E.EN_CURSO)]),
        (limital, [(E.SOLICITADO, E.RECHAZADO)]),
    ]:
        filas = session.exec(
            select(HistorialEstadoAlquiler)
            .where(HistorialEstadoAlquiler.alquiler_id == clave)
            .order_by(HistorialEstadoAlquiler.id)
        ).all()[1:]
        assert [(h.estado_anterior, h.estado_nuevo) for h in filas] == esperados
        assert all(h.usuario_id == actor and h.fecha for h in filas)


@pytest.mark.parametrize(
    "origen,accion,destino",
    [
        (E.SOLICITADO, "rechazar", E.RECHAZADO),
        (E.SOLICITADO, "cancelar", E.CANCELADO),
        (E.CONFIRMADO, "cancelar", E.CANCELADO),
    ],
)
def test_otras_transiciones(client, session, pedir, propietario, cliente, origen, accion, destino):
    id_ = pedir()
    if origen == E.CONFIRMADO:
        assert client.post(f"/alquileres/{id_}/confirmar", headers=propietario).status_code == 204
    headers = cliente if accion == "cancelar" else propietario
    assert client.post(f"/alquileres/{id_}/{accion}", headers=headers).status_code == 204
    assert session.get(Alquiler, id_).estado == destino
    h = session.exec(select(HistorialEstadoAlquiler).order_by(HistorialEstadoAlquiler.id.desc())).first()
    assert (h.estado_anterior, h.estado_nuevo, h.usuario_id) == (
        origen,
        destino,
        client.get("/me", headers=headers).json()["id"],
    )


def test_estados_invalidos(client, session, pedir, propietario, cliente):
    id_ = pedir()
    validas = {E.SOLICITADO: {"confirmar", "rechazar", "cancelar"}, E.CONFIRMADO: {"entregar", "cancelar"}}
    for estado in E:
        alquiler = session.get(Alquiler, id_)
        alquiler.estado = estado
        session.commit()
        for accion in {"confirmar", "rechazar", "entregar", "cancelar"} - validas.get(estado, set()):
            headers = cliente if accion == "cancelar" else propietario
            assert client.post(f"/alquileres/{id_}/{accion}", headers=headers).status_code == 400
    assert len(session.exec(select(HistorialEstadoAlquiler)).all()) == 1


def test_propiedad_y_conflicto(client, session, pedir, cliente, propietario, otro_propietario):
    id_, otro = pedir(), pedir()
    for accion in ["confirmar", "rechazar", "entregar"]:
        assert client.post(f"/alquileres/{id_}/{accion}", headers=otro_propietario).status_code == 403
    alquiler = session.get(Alquiler, otro)
    alquiler.estado = E.EN_CURSO
    session.commit()
    assert client.post(f"/alquileres/{id_}/confirmar", headers=propietario).status_code == 409
    assert session.get(Alquiler, id_).estado == E.SOLICITADO
    # Otro cliente validado, con permiso para cancelar pero ajeno al alquiler.
    client.post("/me/roles", headers=otro_propietario, json={"rol": "CLIENTE"}).raise_for_status()
    assert client.post(f"/alquileres/{id_}/cancelar", headers=otro_propietario).status_code == 403


@pytest.mark.parametrize(
    "atraso,recargo,devuelto,deuda",
    [
        (0, 0, 3000, 0),
        (1, 1500, 1500, 0),
        (3, 4500, 0, 1500),
    ],
)
def test_devolucion(client, session, pedir, propietario, cliente, otro_propietario, atraso, recargo, devuelto, deuda):
    alquiler_id = pedir()
    ruta = f"/alquileres/{alquiler_id}"
    devolver = f"{ruta}/devolver"
    assert client.post(devolver, headers=propietario).status_code == 400
    for accion in ("confirmar", "entregar"):
        assert client.post(f"{ruta}/{accion}", headers=propietario).status_code == 204
    alquiler = session.get(Alquiler, alquiler_id)
    alquiler.fecha_fin = fecha_de_hoy() - timedelta(days=atraso)
    alquiler.fecha_inicio = alquiler.fecha_fin - timedelta(days=2)
    session.commit()
    for headers, codigo in [({}, 401), (cliente, 403), (otro_propietario, 403)]:
        assert client.post(devolver, headers=headers).status_code == codigo

    respuesta = client.post(devolver, headers=propietario)
    assert respuesta.status_code == 200, respuesta.text
    resultado = respuesta.json()
    assert resultado["dias_atraso"] == atraso
    assert tuple(Decimal(resultado[k]) for k in ("recargo", "deposito_devuelto", "deuda")) == (recargo, devuelto, deuda)
    session.expire_all()
    assert alquiler.estado == E.FINALIZADO
    assert alquiler.fecha_devolucion == fecha_de_hoy()
    assert (alquiler.dias_atraso, alquiler.recargo, alquiler.deposito_devuelto, alquiler.deuda) == (
        atraso,
        recargo,
        devuelto,
        deuda,
    )
    assert client.post(devolver, headers=propietario).status_code == 400
    actor = client.get("/me", headers=propietario).json()["id"]
    historial = session.exec(
        select(HistorialEstadoAlquiler).where(
            HistorialEstadoAlquiler.alquiler_id == alquiler_id, HistorialEstadoAlquiler.estado_nuevo == E.FINALIZADO
        )
    ).one()
    assert (historial.estado_anterior, historial.usuario_id) == (E.EN_CURSO, actor)
