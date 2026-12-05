from datetime import date, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import event
from sqlmodel import select

from model.alquileres import Alquiler, EstadoAlquiler
from model.herramientas import Conservacion, EstadoHerramienta, Herramienta
from model.usuarios import Usuario
from tests.api.test_catalogo import datos, ids, preparar, publicar
from tests.conftest import USUARIOS
from utils.fechas import fecha_de_hoy

HOY = fecha_de_hoy()


def cliente_id(session) -> int:
    return session.exec(select(Usuario).where(Usuario.email == USUARIOS["cliente"][0])).one().id


def alquilar(
    session, herramienta_id: int, inicio: date, fin: date, estado: EstadoAlquiler = EstadoAlquiler.CONFIRMADO
) -> Alquiler:
    dias = (fin - inicio).days + 1
    alquiler = Alquiler(
        herramienta_id=herramienta_id,
        cliente_id=cliente_id(session),
        fecha_inicio=inicio,
        fecha_fin=fin,
        dias=dias,
        precio_dia=Decimal("100.00"),
        costo=Decimal("100.00") * dias,
        deposito=Decimal("0.00"),
        estado=estado,
    )
    session.add(alquiler)
    session.commit()
    return alquiler


# --- Catálogo: filtro por disponibilidad (RF-13) ---------------------------------


@pytest.mark.parametrize("estado", [EstadoAlquiler.CONFIRMADO, EstadoAlquiler.EN_CURSO])
def test_catalogo_excluye_ocupadas_en_el_rango(client, session, admin, propietario, estado):
    categoria_id, carreras = preparar(client, admin)
    ocupada = publicar(client, propietario, categoria_id, carreras, nombre="Ocupada")
    libre = publicar(client, propietario, categoria_id, carreras, nombre="Libre")
    alquilar(session, ocupada, HOY + timedelta(days=1), HOY + timedelta(days=3), estado)

    resultado = ids(client.get("/herramientas", params={"desde": str(HOY + timedelta(days=2)),
                                                        "hasta": str(HOY + timedelta(days=4))}))
    assert libre in resultado
    assert ocupada not in resultado


def test_catalogo_no_excluye_por_solicitudes_pendientes(client, session, admin, propietario):
    categoria_id, carreras = preparar(client, admin)
    herramienta = publicar(client, propietario, categoria_id, carreras)
    alquilar(session, herramienta, HOY + timedelta(days=1), HOY + timedelta(days=3), EstadoAlquiler.SOLICITADO)

    resultado = ids(client.get("/herramientas", params={"desde": str(HOY + timedelta(days=2)),
                                                        "hasta": str(HOY + timedelta(days=4))}))
    assert herramienta in resultado


def test_catalogo_fechas_inclusivas(client, session, admin, propietario):
    categoria_id, carreras = preparar(client, admin)
    herramienta = publicar(client, propietario, categoria_id, carreras)
    alquilar(session, herramienta, HOY + timedelta(days=1), HOY + timedelta(days=3))

    # El día 3 se toca: las fechas son inclusivas (RN-04).
    assert herramienta not in ids(
        client.get("/herramientas", params={"desde": str(HOY + timedelta(days=3)),
                                            "hasta": str(HOY + timedelta(days=5))})
    )
    # Desde el día siguiente al fin ya no se superpone.
    assert herramienta in ids(
        client.get("/herramientas", params={"desde": str(HOY + timedelta(days=4)),
                                            "hasta": str(HOY + timedelta(days=5))})
    )


@pytest.mark.parametrize(
    "params",
    [
        {"desde": str(HOY)},
        {"hasta": str(HOY)},
        {"desde": str(HOY + timedelta(days=5)), "hasta": str(HOY)},
    ],
)
def test_catalogo_fechas_invalidas_dan_422(client, admin, params):
    assert client.get("/herramientas", params=params).status_code == 422


def test_catalogo_combina_disponibilidad_con_otros_filtros(client, session, admin, propietario):
    categoria_id, carreras = preparar(client, admin)
    objetivo = publicar(client, propietario, categoria_id, carreras, nombre="Taladro", precio_dia="100.00")
    ocupada = publicar(client, propietario, categoria_id, carreras, nombre="Taladro ocupado", precio_dia="100.00")
    cara = publicar(client, propietario, categoria_id, carreras, nombre="Taladro caro", precio_dia="900.00")
    alquilar(session, ocupada, HOY + timedelta(days=1), HOY + timedelta(days=3))

    params = {
        "q": "taladro",
        "min": "50",
        "max": "200",
        "desde": str(HOY + timedelta(days=2)),
        "hasta": str(HOY + timedelta(days=4)),
    }
    resultado = ids(client.get("/herramientas", params=params))
    assert resultado == [objetivo]
    assert ocupada not in resultado and cara not in resultado


def test_catalogo_con_fechas_no_tiene_n_plus_1(client, session, admin, propietario):
    categoria_id, _ = preparar(client, admin)
    propietario_id = session.exec(select(Usuario).where(Usuario.email == USUARIOS["propietario"][0])).one().id

    def crear(cantidad: int) -> None:
        for i in range(cantidad):
            session.add(
                Herramienta(
                    nombre=f"Herramienta {cantidad}-{i}",
                    descripcion="x",
                    conservacion=Conservacion.BUENA,
                    precio_dia=Decimal("100.00"),
                    deposito=Decimal("0.00"),
                    categoria_id=categoria_id,
                    propietario_id=propietario_id,
                )
            )
        session.commit()

    def contar_selects() -> int:
        engine = session.get_bind()
        sentencias: list[str] = []

        def listener(conn, cursor, statement, parameters, context, executemany):
            if statement.lstrip().upper().startswith("SELECT"):
                sentencias.append(statement)

        event.listen(engine, "before_cursor_execute", listener)
        try:
            params = {"desde": str(HOY), "hasta": str(HOY + timedelta(days=7))}
            assert client.get("/herramientas", params=params).status_code == 200
        finally:
            event.remove(engine, "before_cursor_execute", listener)
        return len(sentencias)

    crear(1)
    con_una = contar_selects()
    crear(4)
    con_cinco = contar_selects()
    assert con_una == con_cinco


# --- Detalle: fechas ocupadas (RF-14) --------------------------------------------


def test_detalle_lista_solo_alquileres_activos_futuros_y_en_orden(client, session, admin, propietario):
    categoria_id, carreras = preparar(client, admin)
    herramienta = publicar(client, propietario, categoria_id, carreras)
    confirmado = alquilar(session, herramienta, HOY, HOY + timedelta(days=2), EstadoAlquiler.CONFIRMADO)
    en_curso = alquilar(session, herramienta, HOY + timedelta(days=1), HOY + timedelta(days=4), EstadoAlquiler.EN_CURSO)
    termina_hoy = alquilar(session, herramienta, HOY, HOY, EstadoAlquiler.CONFIRMADO)
    alquilar(session, herramienta, HOY, HOY + timedelta(days=1), EstadoAlquiler.SOLICITADO)
    alquilar(session, herramienta, HOY - timedelta(days=5), HOY - timedelta(days=1), EstadoAlquiler.CONFIRMADO)

    respuesta = client.get(f"/herramientas/{herramienta}")
    assert respuesta.status_code == 200
    ocupados = respuesta.json()["ocupados"]
    assert ocupados == [
        {"fecha_inicio": str(HOY), "fecha_fin": str(HOY + timedelta(days=2))},
        {"fecha_inicio": str(HOY), "fecha_fin": str(HOY)},
        {"fecha_inicio": str(HOY + timedelta(days=1)), "fecha_fin": str(HOY + timedelta(days=4))},
    ]
    assert {confirmado.id, en_curso.id, termina_hoy.id}


def test_detalle_sin_alquileres_tiene_lista_vacia(client, admin, propietario):
    categoria_id, carreras = preparar(client, admin)
    herramienta = publicar(client, propietario, categoria_id, carreras)
    assert client.get(f"/herramientas/{herramienta}").json()["ocupados"] == []


# --- RN-11: no pausar ni sacar de servicio con alquileres activos ----------------


@pytest.mark.parametrize("estado", [EstadoHerramienta.INACTIVA, EstadoHerramienta.FUERA_DE_SERVICIO])
def test_rn11_bloquea_pausar_con_alquiler_activo(client, session, admin, propietario, estado):
    categoria_id, carreras = preparar(client, admin)
    herramienta = publicar(client, propietario, categoria_id, carreras)
    alquilar(session, herramienta, HOY, HOY + timedelta(days=2), EstadoAlquiler.CONFIRMADO)

    cambios = datos(categoria_id, carreras, estado=estado.value)
    respuesta = client.patch(f"/herramientas/{herramienta}", json=cambios, headers=propietario)
    assert respuesta.status_code == 400
    session.expire_all()
    assert session.get(Herramienta, herramienta).estado == EstadoHerramienta.ACTIVA


def test_rn11_permite_editar_otros_campos_si_ya_esta_pausada(client, session, admin, propietario):
    categoria_id, carreras = preparar(client, admin)
    herramienta = publicar(client, propietario, categoria_id, carreras)
    session.get(Herramienta, herramienta).estado = EstadoHerramienta.INACTIVA
    session.commit()
    alquilar(session, herramienta, HOY, HOY + timedelta(days=2), EstadoAlquiler.CONFIRMADO)

    cambios = datos(categoria_id, carreras, nombre="Renombrada")
    respuesta = client.patch(f"/herramientas/{herramienta}", json=cambios, headers=propietario)
    assert respuesta.status_code == 200
    session.expire_all()
    assert session.get(Herramienta, herramienta).nombre == "Renombrada"


def test_rn11_permite_pausar_cuando_los_alquileres_terminaron(client, session, admin, propietario):
    categoria_id, carreras = preparar(client, admin)
    herramienta = publicar(client, propietario, categoria_id, carreras)
    alquilar(session, herramienta, HOY, HOY + timedelta(days=2), EstadoAlquiler.FINALIZADO)
    alquilar(session, herramienta, HOY, HOY + timedelta(days=2), EstadoAlquiler.RECHAZADO)

    cambios = datos(categoria_id, carreras, estado="INACTIVA")
    respuesta = client.patch(f"/herramientas/{herramienta}", json=cambios, headers=propietario)
    assert respuesta.status_code == 200
    session.expire_all()
    assert session.get(Herramienta, herramienta).estado == EstadoHerramienta.INACTIVA


# --- Mis herramientas: solicitudes pendientes (RF-11) ----------------------------


def test_mis_herramientas_cuenta_solo_solicitudes_pendientes(client, session, admin, propietario, otro_propietario):
    categoria_id, carreras = preparar(client, admin)
    con_pendientes = publicar(client, propietario, categoria_id, carreras, nombre="Con pendientes")
    sin_pendientes = publicar(client, propietario, categoria_id, carreras, nombre="Sin pendientes")
    ajena = publicar(client, otro_propietario, categoria_id, carreras, nombre="Ajena")

    alquilar(session, con_pendientes, HOY, HOY + timedelta(days=1), EstadoAlquiler.SOLICITADO)
    alquilar(session, con_pendientes, HOY + timedelta(days=2), HOY + timedelta(days=3), EstadoAlquiler.SOLICITADO)
    alquilar(session, con_pendientes, HOY + timedelta(days=4), HOY + timedelta(days=5), EstadoAlquiler.CONFIRMADO)
    alquilar(session, con_pendientes, HOY + timedelta(days=6), HOY + timedelta(days=7), EstadoAlquiler.RECHAZADO)
    alquilar(session, ajena, HOY, HOY + timedelta(days=1), EstadoAlquiler.SOLICITADO)

    respuesta = client.get("/me/herramientas", headers=propietario)
    assert respuesta.status_code == 200
    items = {item["id"]: item for item in respuesta.json()}
    assert items[con_pendientes]["solicitudes_pendientes"] == 2
    assert items[sin_pendientes]["solicitudes_pendientes"] == 0
    assert ajena not in items


# --- Índice de disponibilidad ----------------------------------------------------


def test_existe_indice_de_herramienta_y_fechas():
    indice = next(i for i in Alquiler.__table__.indexes if i.name == "ix_alquiler_herramienta_fechas")
    assert [columna.name for columna in indice.columns] == ["herramienta_id", "fecha_inicio", "fecha_fin"]
