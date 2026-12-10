from decimal import Decimal

import pytest
from sqlalchemy import event
from sqlmodel import select

from model.herramientas import Conservacion, Herramienta
from model.usuarios import Usuario
from tests.api.test_herramientas import post_herramienta
from tests.conftest import USUARIOS


def preparar(client, admin) -> tuple[int, list[int]]:
    categoria = client.post("/categorias", json={"nombre": "Catálogo"}, headers=admin)
    assert categoria.status_code == 201, categoria.text
    carreras = [c["id"] for c in client.get("/carreras").json()[:2]]
    return categoria.json()["id"], carreras


def datos(categoria_id: int, carreras: list[int], **cambios) -> dict:
    base = {
        "nombre": "Taladro",
        "descripcion": "Taladro de 750 W",
        "materias": "Electrónica I",
        "conservacion": "MUY_BUENA",
        "precio_dia": "1500.00",
        "deposito": "3000.00",
        "categoria_id": categoria_id,
        "carreras": carreras,
    }
    base.update(cambios)
    return base


def publicar(client, propietario, categoria_id: int, carreras: list[int], **cambios) -> int:
    respuesta = post_herramienta(client, propietario, datos(categoria_id, carreras, **cambios))
    assert respuesta.status_code == 201, respuesta.text
    return respuesta.json()["id"]


def ids(respuesta) -> list[int]:
    assert respuesta.status_code == 200, respuesta.text
    return [item["id"] for item in respuesta.json()]


def test_catalogo_solo_activas_no_ocultas_de_validados(client, session, admin, propietario):
    categoria_id, carreras = preparar(client, admin)
    activa = publicar(client, propietario, categoria_id, carreras, nombre="Activa")
    inactiva = publicar(client, propietario, categoria_id, carreras, nombre="Inactiva")
    oculta = publicar(client, propietario, categoria_id, carreras, nombre="Oculta")

    cambios = datos(categoria_id, carreras, nombre="Inactiva", estado="INACTIVA")
    assert client.patch(f"/herramientas/{inactiva}", json=cambios, headers=propietario).status_code == 200

    session.expire_all()
    session.get(Herramienta, oculta).oculta = True
    session.commit()

    pendiente_id = session.exec(
        select(Usuario).where(Usuario.email == USUARIOS["propietario_pendiente"][0])
    ).one().id
    de_pendiente = Herramienta(
        nombre="De pendiente",
        descripcion="No debe aparecer",
        conservacion=Conservacion.BUENA,
        precio_dia=Decimal("100.00"),
        deposito=Decimal("0.00"),
        categoria_id=categoria_id,
        propietario_id=pendiente_id,
    )
    session.add(de_pendiente)
    session.commit()

    resultado = ids(client.get("/herramientas"))
    assert activa in resultado
    assert inactiva not in resultado
    assert oculta not in resultado
    assert de_pendiente.id not in resultado


def test_catalogo_filtra_por_texto(client, admin, propietario):
    categoria_id, carreras = preparar(client, admin)
    taladro = publicar(
        client, propietario, categoria_id, carreras, nombre="Taladro percutor", materias="Otra"
    )
    publicar(
        client, propietario, categoria_id, carreras,
        nombre="Soldador", descripcion="Soldador de estaño", materias="Taller",
    )
    publicar(
        client, propietario, categoria_id, carreras,
        nombre="Multímetro", descripcion="Digital", materias="Electrónica I",
    )

    assert ids(client.get("/herramientas", params={"q": "TALADRO"})) == [taladro]
    assert len(ids(client.get("/herramientas", params={"q": "estaño"}))) == 1
    assert len(ids(client.get("/herramientas", params={"q": "electrónica"}))) == 1


@pytest.mark.parametrize(
    ("q", "esperadas"),
    [
        ("100%", {"Llave 100%"}),
        ("_", {"Pinza_corte"}),
        ("3/4", {"Tubo 3/4"}),
        ("\\", set()),
        ("LLAVE", {"Llave 100%", "Llave 100 mm"}),  # una búsqueda común sigue funcionando
    ],
)
def test_catalogo_busca_los_simbolos_tal_cual(client, admin, propietario, q, esperadas):
    categoria_id, carreras = preparar(client, admin)
    for nombre in ("Llave 100%", "Llave 100 mm", "Pinza_corte", "Tubo 3/4"):
        publicar(client, propietario, categoria_id, carreras, nombre=nombre, descripcion="d", materias=None)
    assert {h["nombre"] for h in client.get("/herramientas", params={"q": q}).json()} == esperadas


def test_catalogo_filtra_por_categoria(client, admin, propietario):
    uno = client.post("/categorias", json={"nombre": "Uno"}, headers=admin).json()["id"]
    dos = client.post("/categorias", json={"nombre": "Dos"}, headers=admin).json()["id"]
    carreras = [c["id"] for c in client.get("/carreras").json()[:1]]
    en_uno = publicar(client, propietario, uno, carreras, nombre="En uno")
    publicar(client, propietario, dos, carreras, nombre="En dos")

    assert ids(client.get("/herramientas", params={"categoria": uno})) == [en_uno]


def test_catalogo_filtra_por_carrera(client, admin, propietario):
    categoria_id, carreras = preparar(client, admin)
    en_uno = publicar(client, propietario, categoria_id, [carreras[0]], nombre="Carrera uno")
    publicar(client, propietario, categoria_id, [carreras[1]], nombre="Carrera dos")

    assert ids(client.get("/herramientas", params={"carrera": carreras[0]})) == [en_uno]


def id_de(session, usuario: str) -> int:
    return session.exec(select(Usuario).where(Usuario.email == USUARIOS[usuario][0])).one().id


def test_catalogo_filtra_por_propietario(client, session, admin, propietario, otro_propietario):
    # #144: las publicaciones de una persona, para su perfil público.
    categoria_id, carreras = preparar(client, admin)
    mia = publicar(client, propietario, categoria_id, carreras, nombre="Mía")
    publicar(client, otro_propietario, categoria_id, carreras, nombre="De otro")

    respuesta = client.get("/herramientas", params={"propietario": id_de(session, "propietario")})
    assert ids(respuesta) == [mia]
    assert respuesta.headers["X-Total-Count"] == "1"


def test_filtro_por_propietario_respeta_las_reglas_del_catalogo(client, session, admin, propietario):
    # #144: solo lo que cualquiera puede ver en el catálogo: ni inactivas ni ocultas (RF-12, RF-23).
    categoria_id, carreras = preparar(client, admin)
    activa = publicar(client, propietario, categoria_id, carreras, nombre="Activa")
    inactiva = publicar(client, propietario, categoria_id, carreras, nombre="Inactiva")
    oculta = publicar(client, propietario, categoria_id, carreras, nombre="Oculta")
    cambios = datos(categoria_id, carreras, nombre="Inactiva", estado="INACTIVA")
    assert client.patch(f"/herramientas/{inactiva}", json=cambios, headers=propietario).status_code == 200
    session.expire_all()
    session.get(Herramienta, oculta).oculta = True
    session.commit()

    assert ids(client.get("/herramientas", params={"propietario": id_de(session, "propietario")})) == [activa]


def test_filtro_por_propietario_no_validado_no_muestra_nada(client, session, admin):
    # RN-02: un propietario PENDIENTE no aparece en el catálogo, tampoco filtrando por él.
    categoria_id, _ = preparar(client, admin)
    pendiente_id = id_de(session, "propietario_pendiente")
    session.add(Herramienta(
        nombre="De pendiente", descripcion="No debe aparecer", conservacion=Conservacion.BUENA,
        precio_dia=Decimal("100.00"), deposito=Decimal("0.00"), categoria_id=categoria_id, propietario_id=pendiente_id,
    ))
    session.commit()

    assert ids(client.get("/herramientas", params={"propietario": pendiente_id})) == []


def test_filtro_por_propietario_se_combina(client, session, admin, propietario):
    categoria_id, carreras = preparar(client, admin)
    taladro = publicar(client, propietario, categoria_id, carreras, nombre="Taladro")
    publicar(client, propietario, categoria_id, carreras, nombre="Soldador", descripcion="Estación de 60 W")

    params = {"propietario": id_de(session, "propietario"), "q": "taladro"}
    assert ids(client.get("/herramientas", params=params)) == [taladro]


def test_catalogo_filtra_por_precio(client, admin, propietario):
    categoria_id, carreras = preparar(client, admin)
    barata = publicar(client, propietario, categoria_id, carreras, nombre="Barata", precio_dia="100.00")
    media = publicar(client, propietario, categoria_id, carreras, nombre="Media", precio_dia="200.00")
    cara = publicar(client, propietario, categoria_id, carreras, nombre="Cara", precio_dia="300.00")

    assert ids(client.get("/herramientas", params={"min": "150", "max": "250"})) == [media]
    assert set(ids(client.get("/herramientas", params={"min": "200"}))) == {media, cara}
    assert set(ids(client.get("/herramientas", params={"max": "100"}))) == {barata}


def test_catalogo_combina_filtros(client, admin, propietario):
    uno = client.post("/categorias", json={"nombre": "Uno"}, headers=admin).json()["id"]
    dos = client.post("/categorias", json={"nombre": "Dos"}, headers=admin).json()["id"]
    carreras = [c["id"] for c in client.get("/carreras").json()[:2]]
    objetivo = publicar(client, propietario, uno, [carreras[0]], nombre="Taladro", precio_dia="100.00")
    publicar(client, propietario, uno, [carreras[0]], nombre="Taladro caro", precio_dia="900.00")
    publicar(client, propietario, dos, [carreras[1]], nombre="Taladro otra categoría", precio_dia="100.00")

    params = {"q": "taladro", "categoria": uno, "carrera": carreras[0], "min": "50", "max": "200"}
    assert ids(client.get("/herramientas", params=params)) == [objetivo]


def test_catalogo_pagina(client, session, admin, propietario):
    categoria_id, _ = preparar(client, admin)
    propietario_id = session.exec(select(Usuario).where(Usuario.email == USUARIOS["propietario"][0])).one().id
    for i in range(25):
        session.add(
            Herramienta(
                nombre=f"Herramienta {i:02d}",
                descripcion="x",
                conservacion=Conservacion.BUENA,
                precio_dia=Decimal("100.00"),
                deposito=Decimal("0.00"),
                categoria_id=categoria_id,
                propietario_id=propietario_id,
            )
        )
    session.commit()

    assert len(ids(client.get("/herramientas"))) == 20
    assert len(ids(client.get("/herramientas", params={"limit": 100}))) == 25
    assert client.get("/herramientas", params={"limit": 101}).status_code == 422
    assert len(ids(client.get("/herramientas", params={"offset": 20}))) == 5


def test_catalogo_incluye_relaciones_sin_datos_privados(client, admin, propietario):
    categoria_id, carreras = preparar(client, admin)
    publicar(client, propietario, categoria_id, carreras)

    item = client.get("/herramientas").json()[0]
    assert item["categoria"] == {"id": categoria_id, "nombre": "Catálogo"}
    assert {c["id"] for c in item["carreras"]} == set(carreras)
    assert "email" not in item["propietario"]
    assert "telefono" not in item["propietario"]
    assert item["propietario"]["nombre"]
    assert item["propietario"]["apellido"]


def test_catalogo_no_tiene_n_plus_1(client, session, admin, propietario):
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
            assert client.get("/herramientas").status_code == 200
        finally:
            event.remove(engine, "before_cursor_execute", listener)
        return len(sentencias)

    crear(1)
    con_una = contar_selects()
    crear(19)
    con_veinte = contar_selects()
    assert con_una == con_veinte == 7  # total, catálogo, categoría, carreras, propietario, fotos y reputación
