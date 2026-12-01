import pytest
from sqlmodel import Session

from model.categorias import Categoria


def crear_categoria(client, admin, nombre: str, descripcion: str | None = None) -> int:
    respuesta = client.post("/categorias", json={"nombre": nombre, "descripcion": descripcion}, headers=admin)
    assert respuesta.status_code == 201, respuesta.text
    return respuesta.json()["id"]


def test_listar_categorias_es_publico_y_ordenado(client, admin):
    crear_categoria(client, admin, "Mecánica", "Herramientas de taller")
    crear_categoria(client, admin, "Electrónica")
    respuesta = client.get("/categorias")
    assert respuesta.status_code == 200
    assert [c["nombre"] for c in respuesta.json()] == ["Electrónica", "Mecánica"]
    assert set(respuesta.json()[0]) == {"id", "nombre", "descripcion"}


@pytest.mark.parametrize(
    ("metodo", "ruta"),
    [("post", "/categorias"), ("patch", "/categorias/1"), ("delete", "/categorias/1")],
)
def test_escritura_sin_token_devuelve_401(client, seed, metodo, ruta):
    respuesta = client.request(metodo, ruta, json={"nombre": "Química"})
    assert respuesta.status_code == 401


@pytest.mark.parametrize("usuario", ["cliente", "propietario"])
@pytest.mark.parametrize(
    ("metodo", "ruta"),
    [("post", "/categorias"), ("patch", "/categorias/1"), ("delete", "/categorias/1")],
)
def test_escritura_sin_permiso_devuelve_403(request, client, usuario, metodo, ruta):
    headers = request.getfixturevalue(usuario)
    respuesta = client.request(metodo, ruta, json={"nombre": "Química"}, headers=headers)
    assert respuesta.status_code == 403


def test_admin_crea_edita_y_borra(client, session: Session, admin):
    creada = client.post("/categorias", json={"nombre": "  Química ", "descripcion": "Vidrio"}, headers=admin)
    assert creada.status_code == 201
    categoria_id = creada.json()["id"]
    session.expire_all()
    assert session.get(Categoria, categoria_id).nombre == "Química"

    editada = client.patch(f"/categorias/{categoria_id}", json={"nombre": "Laboratorio"}, headers=admin)
    assert editada.status_code == 200
    assert editada.json() == {"id": categoria_id}
    session.expire_all()
    assert session.get(Categoria, categoria_id).nombre == "Laboratorio"

    borrada = client.delete(f"/categorias/{categoria_id}", headers=admin)
    assert borrada.status_code == 200
    assert borrada.json() == {"msg": "Categoría borrada"}
    assert session.get(Categoria, categoria_id) is None


def test_nombre_repetido_devuelve_409(client, admin):
    crear_categoria(client, admin, "Electrónica")
    repetida = client.post("/categorias", json={"nombre": "Electrónica"}, headers=admin)
    assert repetida.status_code == 409
    assert repetida.json() == {"detail": "Ya existe una categoría con ese nombre"}


def test_editar_con_nombre_repetido_devuelve_409(client, admin):
    crear_categoria(client, admin, "Electrónica")
    otra_id = crear_categoria(client, admin, "Mecánica")
    respuesta = client.patch(f"/categorias/{otra_id}", json={"nombre": "Electrónica"}, headers=admin)
    assert respuesta.status_code == 409
    # Guardar el mismo nombre que ya tiene no es un conflicto.
    assert client.patch(f"/categorias/{otra_id}", json={"nombre": "Mecánica"}, headers=admin).status_code == 200


@pytest.mark.parametrize("nombre", ["", " ", "x" * 61])
def test_nombre_invalido_devuelve_422(client, admin, nombre):
    respuesta = client.post("/categorias", json={"nombre": nombre}, headers=admin)
    assert respuesta.status_code == 422


@pytest.mark.parametrize("metodo", ["patch", "delete"])
def test_categoria_inexistente_devuelve_404(client, admin, metodo):
    respuesta = client.request(metodo, "/categorias/999", json={"nombre": "Química"}, headers=admin)
    assert respuesta.status_code == 404
    assert respuesta.json() == {"detail": "Categoría no encontrada"}


def test_no_se_borra_una_categoria_con_herramientas(client, admin, propietario):
    # RF-06: el control llegó con la #19, que crea la tabla `herramienta`.
    categoria_id = crear_categoria(client, admin, "Eléctricas")
    carrera_id = client.get("/carreras").json()[0]["id"]
    publicada = client.post(
        "/herramientas",
        json={
            "nombre": "Taladro",
            "descripcion": "Taladro de 750 W",
            "conservacion": "BUENA",
            "precio_dia": "1500.00",
            "deposito": "3000.00",
            "categoria_id": categoria_id,
            "carreras": [carrera_id],
        },
        headers=propietario,
    )
    assert publicada.status_code == 201

    respuesta = client.delete(f"/categorias/{categoria_id}", headers=admin)
    assert respuesta.status_code == 400
    assert respuesta.json() == {"detail": "La categoría tiene herramientas asociadas"}
