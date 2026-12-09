# #37: la reputación se ve donde se decide (catálogo, detalle y solicitudes), sin una consulta por fila.
from datetime import timedelta

from sqlmodel import select

from model import permisos as P
from model.calificaciones import Calificacion
from model.usuarios import Usuario
from tests.api.test_catalogo import preparar, publicar
from tests.api.test_disponibilidad import HOY, alquilar
from tests.conftest import USUARIOS


def usuario_id(session, clave: str) -> int:
    return session.exec(select(Usuario).where(Usuario.email == USUARIOS[clave][0])).one().id


def calificar(session, herramienta_id: int, autor: int, calificado: int, rol: str, puntaje: int) -> None:
    # Cada calificación necesita su alquiler: hay una sola por parte y por alquiler (RN-09).
    alquiler = alquilar(session, herramienta_id, HOY - timedelta(days=9), HOY - timedelta(days=8))
    session.add(Calificacion(puntaje=puntaje, alquiler_id=alquiler.id, autor_id=autor, calificado_id=calificado,
                             rol_calificado=rol))
    session.commit()


def test_catalogo_y_detalle_traen_la_reputacion_del_propietario(client, session, admin, propietario, otro_propietario):
    categoria_id, carreras = preparar(client, admin)
    calificada = publicar(client, propietario, categoria_id, carreras, nombre="Calificada")
    publicar(client, otro_propietario, categoria_id, carreras, nombre="Sin calificar")
    prop, cliente = usuario_id(session, "propietario"), usuario_id(session, "cliente")
    calificar(session, calificada, cliente, prop, P.PROPIETARIO, 5)
    calificar(session, calificada, cliente, prop, P.PROPIETARIO, 4)
    calificar(session, calificada, cliente, prop, P.CLIENTE, 1)  # como cliente: no cuenta para el catálogo

    catalogo = {h["nombre"]: h["reputacion_propietario"] for h in client.get("/herramientas").json()}
    assert catalogo["Calificada"] == {"promedio": 4.5, "cantidad": 2}
    assert catalogo["Sin calificar"] == {"promedio": None, "cantidad": 0}
    detalle = client.get(f"/herramientas/{calificada}").json()
    assert detalle["reputacion_propietario"] == {"promedio": 4.5, "cantidad": 2}


def test_las_solicitudes_traen_la_reputacion_del_cliente_como_cliente(client, session, admin, propietario, cliente):
    categoria_id, carreras = preparar(client, admin)
    herramienta = publicar(client, propietario, categoria_id, carreras)
    prop, cli = usuario_id(session, "propietario"), usuario_id(session, "cliente")
    calificar(session, herramienta, prop, cli, P.CLIENTE, 3)
    calificar(session, herramienta, prop, cli, P.PROPIETARIO, 5)  # otro rol: no se mezcla

    solicitudes = client.get("/alquileres", headers=propietario, params={"como": "propietario"}).json()
    assert {s["otra_parte"]["id"] for s in solicitudes} == {cli}
    assert all(s["reputacion_otra_parte"] == {"promedio": 3.0, "cantidad": 1} for s in solicitudes)

    # Del otro lado, el cliente ve al propietario como propietario (sin calificaciones en ese rol).
    mias = client.get("/alquileres", headers=cliente, params={"como": "cliente"}).json()
    assert all(s["reputacion_otra_parte"] == {"promedio": None, "cantidad": 0} for s in mias)
