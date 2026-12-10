from datetime import timedelta
from decimal import Decimal

import pytest
from sqlmodel import select

from model.alquileres import Alquiler, EstadoAlquiler, HistorialEstadoAlquiler
from model.herramientas import EstadoHerramienta, Herramienta
from model.usuarios import EstadoUsuario, Usuario
from tests.api.test_herramientas import datos, post_herramienta, preparar
from tests.conftest import USUARIOS, login
from utils.fechas import fecha_de_hoy


@pytest.fixture
def solicitud(client, admin, propietario):
    categoria, carreras = preparar(client, admin)
    creada = post_herramienta(client, propietario, datos(categoria, carreras))
    assert creada.status_code == 201
    hoy = fecha_de_hoy()
    return {"herramienta_id": creada.json()["id"], "fecha_inicio": str(hoy), "fecha_fin": str(hoy + timedelta(days=2))}


def test_solicitud_y_detalle(client, session, solicitud, cliente, propietario, otro_propietario):
    respuesta = client.post("/alquileres", headers=cliente, json=solicitud)
    assert respuesta.status_code == 201, respuesta.text
    ruta = f"/alquileres/{respuesta.json()['id']}"
    herramienta = session.get(Herramienta, solicitud["herramienta_id"])
    herramienta.precio_dia = Decimal("17")
    session.commit()
    for parte in (cliente, propietario):
        detalle = client.get(ruta, headers=parte)
        assert detalle.status_code == 200
        info = detalle.json()
        assert info["estado"] == "SOLICITADO"
        assert info["dias"] == 3
        assert tuple(Decimal(info[k]) for k in ("precio_dia", "costo", "deposito")) == (1500, 4500, 3000)
    h = session.exec(select(HistorialEstadoAlquiler)).one()
    assert (h.estado_anterior, h.estado_nuevo, h.usuario_id) == (None, EstadoAlquiler.SOLICITADO, info["cliente_id"])
    assert client.get(ruta, headers=otro_propietario).status_code == 403
    ajeno = login(client, USUARIOS["otro_cliente"][0])
    assert client.get(ruta, headers=ajeno).status_code == 403
    assert client.post(ruta + "/cancelar", headers=ajeno).status_code == 403
    assert client.get(ruta).status_code == 401


@pytest.mark.parametrize("caso", ["propia", "oculta", "inactiva", "suspendido", "pasado", "fin_anterior", "31_dias"])
def test_rechaza_solicitud(client, session, solicitud, cliente, caso):
    herramienta = session.get(Herramienta, solicitud["herramienta_id"])
    if caso == "propia":
        herramienta.propietario_id = session.exec(select(Usuario).where(Usuario.email == "cliente@email.com")).one().id
    elif caso == "oculta":
        herramienta.oculta = True
    elif caso == "inactiva":
        herramienta.estado = EstadoHerramienta.INACTIVA
    elif caso == "suspendido":
        herramienta.propietario.estado = EstadoUsuario.SUSPENDIDO
    elif caso == "pasado":
        solicitud["fecha_inicio"] = str(fecha_de_hoy() - timedelta(days=1))
    elif caso == "fin_anterior":
        solicitud["fecha_fin"] = str(fecha_de_hoy() - timedelta(days=1))
    else:
        solicitud["fecha_fin"] = str(fecha_de_hoy() + timedelta(days=30))
    session.commit()
    assert client.post("/alquileres", headers=cliente, json=solicitud).status_code == 400
    assert not session.exec(select(Alquiler)).all()


def test_permisos_solicitar(client, solicitud, pendiente, propietario):
    for headers, estado in [({}, 401), (pendiente, 403), (propietario, 403)]:
        assert client.post("/alquileres", headers=headers, json=solicitud).status_code == estado


@pytest.mark.parametrize("estado", [EstadoAlquiler.CONFIRMADO, EstadoAlquiler.EN_CURSO])
def test_superposicion_inclusiva(client, session, solicitud, cliente, estado):
    creada = client.post("/alquileres", headers=cliente, json=solicitud)
    alquiler = session.get(Alquiler, creada.json()["id"])
    alquiler.estado = estado
    session.commit()
    solicitud["fecha_inicio"] = solicitud["fecha_fin"]
    assert client.post("/alquileres", headers=cliente, json=solicitud).status_code == 409


def test_listado_privado_por_vista(client, solicitud, cliente, propietario, otro_propietario):
    ids = []
    for _ in range(2):
        r = client.post("/alquileres", json=solicitud, headers=cliente)
        assert r.status_code == 201
        ids.append(r.json()["id"])
    for como, persona, otra in [("cliente", cliente, propietario), ("propietario", propietario, cliente)]:
        ruta = f"/alquileres?como={como}"
        filas = client.get(ruta, headers=persona).json()
        assert [f["id"] for f in filas] == ids[::-1]
        perfil = client.get("/me", headers=otra).json()
        assert filas[0]["otra_parte"] == {"id": perfil["id"], "nombre": perfil["nombre"]}
        assert filas[0]["herramienta"]["id"] == solicitud["herramienta_id"]
        assert client.get(ruta + "&limit=1&offset=1", headers=persona).json() == filas[1:]
        assert client.get(ruta + "&estado=FINALIZADO", headers=persona).json() == []
        assert client.get(ruta, headers=otro_propietario).json() == []
        assert client.get(ruta).status_code == 401
