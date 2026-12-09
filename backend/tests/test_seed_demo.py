from decimal import Decimal

import pytest
from sqlmodel import select

from model.alquileres import OCUPADOS, Alquiler, EstadoAlquiler
from model.calificaciones import Calificacion
from model.constancias import Constancia
from model.herramientas import Herramienta
from model.usuarios import EstadoUsuario, Usuario
from repositories.seed import seed_carreras, seed_roles_y_permisos
from seed_demo import HERRAMIENTAS, PASSWORD, USUARIOS, cargar_demo
from utils.fechas import fecha_de_hoy


@pytest.fixture
def demo(session):
    seed_roles_y_permisos(session)
    seed_carreras(session)
    cargar_demo(session)
    return session


def test_cargarla_dos_veces_no_duplica_nada(demo):
    def contar():
        return [len(demo.exec(select(t)).all()) for t in (Usuario, Herramienta, Alquiler, Calificacion)]

    antes = contar()
    cargar_demo(demo)
    assert contar() == antes
    assert antes[:2] == [len(USUARIOS), len(HERRAMIENTAS)]


def test_hay_alquileres_en_todos_los_estados_y_uno_atrasado(demo):
    alquileres = demo.exec(select(Alquiler)).all()
    assert {a.estado for a in alquileres} == set(EstadoAlquiler)
    assert any(a.estado == EstadoAlquiler.EN_CURSO and a.fecha_fin < fecha_de_hoy() for a in alquileres)
    # RN-04: los que ocupan una herramienta no se pisan entre sí.
    ocupados = [a for a in alquileres if a.estado in OCUPADOS]
    assert len({a.herramienta_id for a in ocupados}) == len(ocupados)


def test_todos_ingresan_y_el_catalogo_tiene_mas_de_una_pagina(client, demo):
    for clave in USUARIOS:
        login = client.post("/auth/login", json={"email": f"{clave}@example.com", "password": PASSWORD})
        assert login.status_code == 200, clave
    assert len(demo.exec(select(Usuario).where(Usuario.estado == EstadoUsuario.PENDIENTE)).all()) == 1
    assert len(client.get("/herramientas", params={"offset": 20}).json()) == 1


def test_el_historial_de_la_demo_cierra_con_las_reglas(client, demo):
    login = client.post("/auth/login", json={"email": "cliente2@example.com", "password": PASSWORD}).json()
    headers = {"Authorization": f"Bearer {login['token']}"}
    historial = client.get("/me/historial", headers=headers, params={"como": "cliente"}).json()
    # Osciloscopio: 3 días × 6500, más 2 de atraso.
    assert (historial["cantidad"], Decimal(historial["total"])) == (1, 32500)


def test_el_pendiente_tiene_una_constancia_de_ejemplo(demo):
    # #130: para mostrar en la mesa cómo el ADMIN revisa la constancia antes de validar.
    pendiente = demo.exec(select(Usuario).where(Usuario.email == "pendiente@example.com")).one()
    constancia = demo.exec(select(Constancia).where(Constancia.usuario_id == pendiente.id)).one()
    assert constancia.tipo == "application/pdf"
    assert constancia.datos.startswith(b"%PDF-") and b"FICTICIA" in constancia.datos
