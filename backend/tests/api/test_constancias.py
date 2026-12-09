# #130: constancia de alumno regular o de egreso. Solo la ven su dueño y el ADMIN; el ADMIN puede pedir otra.
import pytest
from sqlmodel import select

from model.constancias import Constancia
from model.usuarios import Usuario
from tests.conftest import USUARIOS

PDF = b"%PDF-1.4 constancia original"
OTRA = b"%PDF-1.4 constancia nueva"


def id_de(session, clave: str) -> int:
    return session.exec(select(Usuario).where(Usuario.email == USUARIOS[clave][0])).one().id


@pytest.fixture
def con_constancia(session, seed) -> int:
    """El usuario pendiente con su constancia, como si se hubiera registrado con ella."""
    usuario_id = id_de(session, "pendiente")
    session.add(Constancia(usuario_id=usuario_id, archivo="abc.pdf", tipo="application/pdf", datos=PDF))
    session.commit()
    return usuario_id


def subir(client, headers, datos: bytes):
    return client.put("/me/constancia", headers=headers, files={"constancia": ("c.pdf", datos, "application/pdf")})


def test_el_duenio_ve_su_constancia_y_su_estado(client, pendiente, con_constancia):
    respuesta = client.get("/me/constancia", headers=pendiente)
    assert respuesta.status_code == 200
    assert respuesta.content == PDF
    assert respuesta.headers["content-type"] == "application/pdf"
    assert "no-store" in respuesta.headers["cache-control"]  # un documento personal no queda en la caché
    perfil = client.get("/me", headers=pendiente).json()
    assert perfil["constancia"]["motivo_rechazo"] is None
    assert perfil["constancia"]["subida_en"]


def test_sin_constancia_da_404_y_el_perfil_la_muestra_vacia(client, cliente):
    assert client.get("/me/constancia", headers=cliente).status_code == 404
    assert client.get("/me", headers=cliente).json()["constancia"] is None


def test_el_admin_la_ve_en_el_listado_y_la_abre(client, admin, con_constancia):
    usuarios = client.get("/usuarios", headers=admin).json()
    por_id = {u["id"]: u for u in usuarios}
    assert por_id[con_constancia]["constancia"]["motivo_rechazo"] is None
    assert all(u["constancia"] is None for u in usuarios if u["id"] != con_constancia)
    respuesta = client.get(f"/usuarios/{con_constancia}/constancia", headers=admin)
    assert respuesta.status_code == 200
    assert respuesta.content == PDF


def test_otro_usuario_no_ve_la_constancia_ajena(client, cliente, propietario, con_constancia):
    # RNF-03: ni un cliente ni un propietario pueden abrir la constancia de otro.
    for headers in (cliente, propietario):
        assert client.get(f"/usuarios/{con_constancia}/constancia", headers=headers).status_code == 403
        respuesta = client.post(f"/usuarios/{con_constancia}/constancia/rechazo", headers=headers,
                                json={"motivo": "x"})
        assert respuesta.status_code == 403


def test_pedir_otra_y_volver_a_subirla(client, session, admin, pendiente, con_constancia):
    motivo = "No se lee el número de legajo"
    respuesta = client.post(f"/usuarios/{con_constancia}/constancia/rechazo", headers=admin, json={"motivo": motivo})
    assert respuesta.status_code == 204
    # El usuario sigue PENDIENTE y ve el motivo en su perfil.
    perfil = client.get("/me", headers=pendiente).json()
    assert perfil["estado"] == "PENDIENTE"
    assert perfil["constancia"]["motivo_rechazo"] == motivo
    # Sube otra: reemplaza el archivo y vuelve a quedar para revisar.
    assert subir(client, pendiente, OTRA).status_code == 204
    session.expire_all()
    constancia = session.exec(select(Constancia).where(Constancia.usuario_id == con_constancia)).one()
    assert constancia.datos == OTRA
    assert constancia.motivo_rechazo is None
    assert constancia.archivo != "abc.pdf"
    assert client.get("/me/constancia", headers=pendiente).content == OTRA


def test_un_pendiente_sin_constancia_la_sube_desde_su_perfil(client, session, seed, pendiente):
    # Los usuarios que se registraron antes de la #130 no tienen constancia.
    assert subir(client, pendiente, PDF).status_code == 204
    assert client.get("/me/constancia", headers=pendiente).content == PDF


@pytest.mark.parametrize(
    ("datos", "mensaje"),
    [(b"texto renombrado", "tiene que ser un PDF"), (b"", "Subí la constancia")],
)
def test_subir_un_archivo_invalido(client, pendiente, con_constancia, datos, mensaje):
    respuesta = subir(client, pendiente, datos)
    assert respuesta.status_code == 400
    assert mensaje in respuesta.json()["detail"]
    assert client.get("/me/constancia", headers=pendiente).content == PDF  # la anterior queda igual


def test_una_cuenta_validada_no_cambia_su_constancia(client, cliente):
    respuesta = subir(client, cliente, PDF)
    assert respuesta.status_code == 400
    assert "espera la validación" in respuesta.json()["detail"]


@pytest.mark.parametrize(
    ("usuario", "motivo", "codigo"),
    [
        ("cliente", "Ilegible", 400),  # ya está validado
        ("pendiente_sin_constancia", "Ilegible", 404),
        ("pendiente", "   ", 400),  # el motivo es obligatorio
        ("inexistente", "Ilegible", 404),
    ],
)
def test_pedir_otra_invalido(client, session, admin, seed, usuario, motivo, codigo):
    if usuario == "inexistente":
        usuario_id = 9999
    elif usuario == "pendiente_sin_constancia":
        usuario_id = id_de(session, "pendiente")
    else:
        usuario_id = id_de(session, usuario)
        if usuario == "pendiente":
            session.add(Constancia(usuario_id=usuario_id, archivo="x.pdf", tipo="application/pdf", datos=PDF))
            session.commit()
    respuesta = client.post(f"/usuarios/{usuario_id}/constancia/rechazo", headers=admin, json={"motivo": motivo})
    assert respuesta.status_code == codigo
