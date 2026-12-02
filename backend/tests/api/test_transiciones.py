from datetime import date, timedelta

import pytest
from sqlmodel import select

from model.alquileres import Alquiler, HistorialEstadoAlquiler
from model.alquileres import EstadoAlquiler as E
from tests.api.test_herramientas import datos, preparar


@pytest.fixture
def pedir(client, admin, propietario, cliente):
    categoria, carreras = preparar(client, admin)
    publicada = client.post("/herramientas", headers=propietario, json=datos(categoria, carreras))
    assert publicada.status_code == 201

    def solicitud(inicio=0, fin=2):
        hoy = date.today()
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
