
from sqlmodel import select

from model.alquileres import Alquiler, EstadoAlquiler, HistorialEstadoAlquiler
from model.usuarios import CambioEstadoUsuario
from tests.api.test_herramientas import datos, post_herramienta, preparar
from utils.fechas import fecha_de_hoy


def test_listado_y_validacion(client, admin, cliente):
    assert client.get("/usuarios").status_code == 401
    assert client.get("/usuarios", headers=cliente).status_code == 403
    filas = client.get("/usuarios?estado=PENDIENTE", headers=admin).json()
    assert len(filas) >= 2
    assert all(
        f["estado"] == "PENDIENTE" and f["legajo"] and f["carrera"]["nombre"] and "password_hash" not in f
        for f in filas
    )
    assert client.get("/usuarios?estado=PENDIENTE&limit=1&offset=1", headers=admin).json() == filas[1:2]
    ruta = f"/usuarios/{filas[0]['id']}/estado"
    assert client.patch(ruta, headers=cliente, json={"estado": "VALIDADO"}).status_code == 403
    assert client.patch(ruta, headers=admin, json={"estado": "VALIDADO"}).status_code == 204
    assert filas[0] not in client.get("/usuarios?estado=PENDIENTE", headers=admin).json()


def test_suspension_y_reactivacion(client, session, admin, propietario, cliente):
    categoria, carreras = preparar(client, admin)
    herramienta = post_herramienta(client, propietario, datos(categoria, carreras)).json()["id"]
    hoy = str(fecha_de_hoy())
    solicitud = client.post(
        "/alquileres", headers=cliente, json={"herramienta_id": herramienta, "fecha_inicio": hoy, "fecha_fin": hoy}
    ).json()["id"]
    propietario_id = client.get("/me", headers=propietario).json()["id"]
    admin_id = client.get("/me", headers=admin).json()["id"]
    ruta = f"/usuarios/{propietario_id}/estado"
    suspension = {"estado": "SUSPENDIDO", "motivo": "Incumplimiento"}
    assert client.patch(f"/usuarios/{admin_id}/estado", headers=admin, json=suspension).status_code == 400
    assert client.patch(ruta, headers=admin, json=suspension | {"motivo": "  "}).status_code == 400
    assert client.patch(ruta, headers=admin, json=suspension).status_code == 204
    assert session.get(Alquiler, solicitud).estado == EstadoAlquiler.RECHAZADO
    fila = session.exec(
        select(HistorialEstadoAlquiler).where(HistorialEstadoAlquiler.estado_nuevo == EstadoAlquiler.RECHAZADO)
    ).one()
    assert (fila.alquiler_id, fila.usuario_id) == (solicitud, admin_id)
    assert session.exec(select(CambioEstadoUsuario)).one().motivo == "Incumplimiento"
    assert (
        client.patch(ruta, headers=admin, json={"estado": "VALIDADO", "motivo": "Revisión completada"}).status_code
        == 204
    )
    assert session.get(Alquiler, solicitud).estado == EstadoAlquiler.RECHAZADO
