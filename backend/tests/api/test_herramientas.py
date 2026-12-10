from decimal import Decimal

import pytest
from sqlmodel import Session, select

from model.herramientas import EstadoHerramienta, Herramienta
from model.usuarios import Usuario
from tests.conftest import USUARIOS


def preparar(client, admin) -> tuple[int, list[int]]:
    categoria = client.post("/categorias", json={"nombre": "Eléctricas"}, headers=admin)
    assert categoria.status_code == 201, categoria.text
    carreras = [c["id"] for c in client.get("/carreras").json()[:2]]
    return categoria.json()["id"], carreras


# Basta con la firma del formato: el servicio mira los primeros bytes, no si la imagen se puede dibujar.
FOTO = b"\xff\xd8\xff\xe0" + b"0" * 100


def post_herramienta(client, headers, body: dict, fotos: tuple[bytes, ...] = (FOTO,)):
    # #143: el alta es un formulario con los datos y de 1 a 3 fotos.
    campos = {clave: valor for clave, valor in body.items() if valor is not None}
    archivos = [("fotos", (f"foto{i}.jpg", foto, "image/jpeg")) for i, foto in enumerate(fotos, start=1)]
    return client.post("/herramientas", headers=headers, data=campos, files=archivos or None)


def datos(categoria_id: int, carreras: list[int], **cambios) -> dict:
    base = {
        "nombre": "Taladro percutor",
        "descripcion": "Taladro de 750 W con maletín",
        "materias": "Electrónica I",
        "conservacion": "MUY_BUENA",
        "precio_dia": "1500.00",
        "deposito": "3000.00",
        "categoria_id": categoria_id,
        "carreras": carreras,
    }
    base.update(cambios)
    return base


def test_propietario_publica_herramienta(client, session: Session, admin, propietario):
    categoria_id, carreras = preparar(client, admin)
    respuesta = post_herramienta(client, propietario, datos(categoria_id, carreras))
    assert respuesta.status_code == 201
    herramienta_id = respuesta.json()["id"]

    session.expire_all()
    herramienta = session.get(Herramienta, herramienta_id)
    propietario_id = session.exec(select(Usuario).where(Usuario.email == USUARIOS["propietario"][0])).one().id
    assert herramienta.nombre == "Taladro percutor"
    assert herramienta.estado == EstadoHerramienta.ACTIVA
    assert herramienta.precio_dia == Decimal("1500.00")
    assert herramienta.propietario_id == propietario_id
    assert {carrera.id for carrera in herramienta.carreras} == set(carreras)


def test_se_publica_con_sus_fotos_en_orden(client, session: Session, admin, propietario):
    # #143: hasta 3 fotos en el alta, en el orden en que se mandaron.
    categoria_id, carreras = preparar(client, admin)
    png = b"\x89PNG\r\n\x1a\n" + b"0" * 100
    respuesta = post_herramienta(client, propietario, datos(categoria_id, carreras), fotos=(FOTO, png, FOTO))
    assert respuesta.status_code == 201, respuesta.text
    fotos = client.get(f"/herramientas/{respuesta.json()['id']}").json()["fotos"]
    assert [f["url"].rsplit(".", 1)[1] for f in fotos] == ["jpg", "png", "jpg"]


@pytest.mark.parametrize("cantidad", [0, 4])
def test_sin_fotos_o_con_mas_de_3_devuelve_422(client, session: Session, admin, propietario, cantidad):
    categoria_id, carreras = preparar(client, admin)
    respuesta = post_herramienta(client, propietario, datos(categoria_id, carreras), fotos=(FOTO,) * cantidad)
    assert respuesta.status_code == 422
    assert session.exec(select(Herramienta)).all() == []


def test_con_una_foto_invalida_no_se_publica_nada(client, session: Session, admin, propietario):
    # #143: se validan todas antes de guardar (RNF-04).
    categoria_id, carreras = preparar(client, admin)
    respuesta = post_herramienta(client, propietario, datos(categoria_id, carreras), fotos=(FOTO, b"no soy una foto"))
    assert respuesta.status_code == 400
    assert respuesta.json() == {"detail": "Solo se aceptan fotos JPG, PNG o WEBP"}
    assert session.exec(select(Herramienta)).all() == []


@pytest.mark.parametrize(
    ("metodo", "ruta"),
    [("post", "/herramientas"), ("patch", "/herramientas/1")],
)
def test_escritura_sin_token_devuelve_401(client, seed, metodo, ruta):
    respuesta = client.request(metodo, ruta, json=datos(1, [1]))
    assert respuesta.status_code == 401


@pytest.mark.parametrize(
    ("metodo", "ruta"),
    [("post", "/herramientas"), ("patch", "/herramientas/1")],
)
def test_cliente_sin_permiso_devuelve_403(client, cliente, metodo, ruta):
    respuesta = client.request(metodo, ruta, json=datos(1, [1]), headers=cliente)
    assert respuesta.status_code == 403


@pytest.mark.parametrize(
    ("metodo", "ruta"),
    [("post", "/herramientas"), ("patch", "/herramientas/1")],
)
def test_propietario_pendiente_devuelve_403(client, propietario_pendiente, metodo, ruta):
    respuesta = client.request(metodo, ruta, json=datos(1, [1]), headers=propietario_pendiente)
    assert respuesta.status_code == 403
    assert respuesta.json() == {"detail": "Tu cuenta no está habilitada para esta acción"}


def test_otro_propietario_no_edita_devuelve_403(client, admin, propietario, otro_propietario):
    categoria_id, carreras = preparar(client, admin)
    creada = post_herramienta(client, propietario, datos(categoria_id, carreras))
    herramienta_id = creada.json()["id"]

    respuesta = client.patch(
        f"/herramientas/{herramienta_id}", json=datos(categoria_id, carreras), headers=otro_propietario
    )
    assert respuesta.status_code == 403
    assert respuesta.json() == {"detail": "Solo el propietario puede editar esta herramienta"}


def test_propietario_edita_y_cambia_estado(client, session: Session, admin, propietario):
    categoria_id, carreras = preparar(client, admin)
    creada = post_herramienta(client, propietario, datos(categoria_id, carreras))
    herramienta_id = creada.json()["id"]

    cambios = datos(categoria_id, carreras, nombre="Taladro nuevo", precio_dia="2000.00", estado="INACTIVA")
    respuesta = client.patch(f"/herramientas/{herramienta_id}", json=cambios, headers=propietario)
    assert respuesta.status_code == 200
    assert respuesta.json() == {"id": herramienta_id}

    session.expire_all()
    herramienta = session.get(Herramienta, herramienta_id)
    assert herramienta.nombre == "Taladro nuevo"
    assert herramienta.precio_dia == Decimal("2000.00")
    assert herramienta.estado == EstadoHerramienta.INACTIVA


def test_editar_inexistente_devuelve_404(client, admin, propietario):
    categoria_id, carreras = preparar(client, admin)
    respuesta = client.patch("/herramientas/999", json=datos(categoria_id, carreras), headers=propietario)
    assert respuesta.status_code == 404
    assert respuesta.json() == {"detail": "Herramienta no encontrada"}


@pytest.mark.parametrize(
    "cambios",
    [
        {"precio_dia": "0"},
        {"precio_dia": "-10"},
        {"deposito": "-1"},
        {"conservacion": "ROTA"},
        {"carreras": []},
        {"nombre": " "},
    ],
)
def test_datos_invalidos_devuelven_422(client, admin, propietario, cambios):
    categoria_id, carreras = preparar(client, admin)
    payload = datos(categoria_id, carreras)
    payload.update(cambios)
    respuesta = post_herramienta(client, propietario, payload)
    assert respuesta.status_code == 422


def test_categoria_inexistente_devuelve_404(client, admin, propietario):
    _, carreras = preparar(client, admin)
    respuesta = post_herramienta(client, propietario, datos(999, carreras))
    assert respuesta.status_code == 404
    assert respuesta.json() == {"detail": "La categoría indicada no existe"}


def test_carrera_inexistente_devuelve_404(client, admin, propietario):
    categoria_id, _ = preparar(client, admin)
    respuesta = post_herramienta(client, propietario, datos(categoria_id, [999]))
    assert respuesta.status_code == 404
    assert respuesta.json() == {"detail": "Alguna de las carreras indicadas no existe"}
