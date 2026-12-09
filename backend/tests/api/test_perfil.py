import pytest

from model import permisos as P


def test_editar_y_sumar_rol(client, pendiente):
    perfil = client.get("/me", headers=pendiente).json()
    assert set(perfil) == {
        "id",
        "nombre",
        "apellido",
        "telefono",
        "email",
        "legajo",
        "estado",
        "carrera",
        "roles",
        "permisos",
        "constancia",  # #130: fecha y motivo de rechazo, sin el archivo
    }
    assert set(perfil["carrera"]) == {"id", "nombre"}
    assert perfil["estado"] == "PENDIENTE"
    cambios = {"nombre": "Ana", "apellido": "Paz", "telefono": "000"}
    assert client.patch("/me", headers=pendiente, json=cambios).status_code == 204
    for _ in range(2):
        assert client.post("/me/roles", headers=pendiente, json={"rol": P.PROPIETARIO}).status_code == 204
    nuevo = client.get("/me", headers=pendiente).json()
    assert nuevo == perfil | cambios | {
        "roles": sorted([P.CLIENTE, P.PROPIETARIO]),
        "permisos": sorted(set(P.ROL_PERMISOS[P.CLIENTE] + P.ROL_PERMISOS[P.PROPIETARIO])),
    }


def test_campos_protegidos(client, cliente):
    for campo in ["email", "legajo", "estado", "roles", "carrera_id", "password_hash"]:
        assert client.patch("/me", headers=cliente, json={campo: "otro"}).status_code == 422
    assert client.post("/me/roles", headers=cliente, json={"rol": "ADMIN"}).status_code == 400
    assert client.get("/me", headers=cliente).json()["roles"] == [P.CLIENTE]


@pytest.mark.parametrize("metodo,ruta", [("GET", "/me"), ("PATCH", "/me"), ("POST", "/me/roles")])
def test_perfil_requiere_token(client, metodo, ruta):
    assert client.request(metodo, ruta, json={"rol": "CLIENTE"}).status_code == 401
