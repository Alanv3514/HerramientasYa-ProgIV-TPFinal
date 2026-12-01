import pytest
from sqlmodel import Session, select

from model.carreras import Carrera
from repositories.seed import CARRERAS_INICIALES, seed_carreras


def id_de(session: Session, nombre: str) -> int:
    return session.exec(select(Carrera).where(Carrera.nombre == nombre)).one().id


def test_listar_carreras_es_publico_y_ordenado(client, seed):
    respuesta = client.get("/carreras")
    assert respuesta.status_code == 200
    assert [c["nombre"] for c in respuesta.json()] == sorted(CARRERAS_INICIALES)
    assert set(respuesta.json()[0]) == {"id", "nombre"}


def test_seed_de_carreras_es_idempotente(session, seed):
    seed_carreras(session)
    assert len(session.exec(select(Carrera)).all()) == len(CARRERAS_INICIALES)
    # Si el ADMIN borró una, reiniciar la API no la vuelve a crear.
    session.delete(session.get(Carrera, id_de(session, "Mecánica")))
    session.commit()
    seed_carreras(session)
    assert len(session.exec(select(Carrera)).all()) == len(CARRERAS_INICIALES) - 1


@pytest.mark.parametrize(
    ("metodo", "ruta"),
    [("post", "/carreras"), ("patch", "/carreras/1"), ("delete", "/carreras/1")],
)
def test_escritura_sin_token_devuelve_401(client, seed, metodo, ruta):
    respuesta = client.request(metodo, ruta, json={"nombre": "Química"})
    assert respuesta.status_code == 401


@pytest.mark.parametrize("usuario", ["cliente", "propietario"])
@pytest.mark.parametrize(
    ("metodo", "ruta"),
    [("post", "/carreras"), ("patch", "/carreras/1"), ("delete", "/carreras/1")],
)
def test_escritura_sin_permiso_devuelve_403(request, client, usuario, metodo, ruta):
    headers = request.getfixturevalue(usuario)
    respuesta = client.request(metodo, ruta, json={"nombre": "Química"}, headers=headers)
    assert respuesta.status_code == 403


def test_admin_crea_edita_y_borra(client, session, admin):
    creada = client.post("/carreras", json={"nombre": "  Química "}, headers=admin)
    assert creada.status_code == 201
    carrera_id = creada.json()["id"]
    assert session.get(Carrera, carrera_id).nombre == "Química"

    editada = client.patch(f"/carreras/{carrera_id}", json={"nombre": "Ingeniería Química"}, headers=admin)
    assert editada.status_code == 200
    assert editada.json() == {"id": carrera_id}
    session.expire_all()
    assert session.get(Carrera, carrera_id).nombre == "Ingeniería Química"

    borrada = client.delete(f"/carreras/{carrera_id}", headers=admin)
    assert borrada.status_code == 200
    assert borrada.json() == {"msg": "Carrera borrada"}
    assert session.get(Carrera, carrera_id) is None


def test_nombre_repetido_devuelve_409(client, session, admin):
    assert client.post("/carreras", json={"nombre": "Electrónica"}, headers=admin).status_code == 409
    otra = id_de(session, "Mecánica")
    respuesta = client.patch(f"/carreras/{otra}", json={"nombre": "Electrónica"}, headers=admin)
    assert respuesta.status_code == 409
    assert respuesta.json() == {"detail": "Ya existe una carrera con ese nombre"}
    # Guardar el mismo nombre que ya tiene no es un conflicto.
    assert client.patch(f"/carreras/{otra}", json={"nombre": "Mecánica"}, headers=admin).status_code == 200


@pytest.mark.parametrize("nombre", ["", " ", "x" * 81])
def test_nombre_invalido_devuelve_422(client, admin, nombre):
    respuesta = client.post("/carreras", json={"nombre": nombre}, headers=admin)
    assert respuesta.status_code == 422


@pytest.mark.parametrize("metodo", ["patch", "delete"])
def test_carrera_inexistente_devuelve_404(client, admin, metodo):
    respuesta = client.request(metodo, "/carreras/999", json={"nombre": "Química"}, headers=admin)
    assert respuesta.status_code == 404
    assert respuesta.json() == {"detail": "Carrera no encontrada"}


def test_no_se_borra_una_carrera_con_usuarios(client, session, admin):
    # Los usuarios del seed de conftest están anotados en la primera carrera.
    con_usuarios = session.exec(select(Carrera)).first().id
    respuesta = client.delete(f"/carreras/{con_usuarios}", headers=admin)
    assert respuesta.status_code == 409
    assert respuesta.json() == {"detail": "La carrera tiene usuarios asociados"}
    assert session.get(Carrera, con_usuarios) is not None


def test_no_se_borra_una_carrera_con_herramientas(client, admin, propietario):
    # RF-24: la carrera se crea sin usuarios para que el rechazo venga de las herramientas.
    carrera = client.post("/carreras", json={"nombre": "Mecatrónica"}, headers=admin).json()
    categoria = client.post("/categorias", json={"nombre": "Eléctricas"}, headers=admin).json()
    publicada = client.post(
        "/herramientas",
        json={
            "nombre": "Taladro",
            "descripcion": "Taladro de 750 W",
            "conservacion": "BUENA",
            "precio_dia": "1500.00",
            "deposito": "3000.00",
            "categoria_id": categoria["id"],
            "carreras": [carrera["id"]],
        },
        headers=propietario,
    )
    assert publicada.status_code == 201

    respuesta = client.delete(f"/carreras/{carrera['id']}", headers=admin)
    assert respuesta.status_code == 409
    assert respuesta.json() == {"detail": "La carrera tiene herramientas asociadas"}
