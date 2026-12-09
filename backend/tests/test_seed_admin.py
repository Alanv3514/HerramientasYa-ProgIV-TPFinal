import logging

from sqlmodel import select

from model.permisos import ADMIN
from model.usuarios import EstadoUsuario, Usuario
from repositories.seed import seed_admin, seed_carreras, seed_roles_y_permisos

EMAIL = "admin@utn.example.org"
CLAVE = "clave-del-admin"


def preparar(session):
    seed_roles_y_permisos(session)
    seed_carreras(session)


def test_crea_el_admin_validado_y_puede_ingresar(client, session):
    preparar(session)
    admin = seed_admin(session, EMAIL, CLAVE)
    assert admin is not None
    assert admin.estado == EstadoUsuario.VALIDADO
    assert [r.name for r in admin.roles] == [ADMIN]
    # Ingresa por la API y tiene los permisos del ADMIN (#132).
    token = client.post("/auth/login", json={"email": EMAIL, "password": CLAVE}).json()["token"]
    assert client.get("/usuarios", headers={"Authorization": f"Bearer {token}"}).status_code == 200


def test_no_lo_duplica_ni_pisa_la_contrasena(session):
    preparar(session)
    seed_admin(session, EMAIL, CLAVE)
    hash_original = session.exec(select(Usuario).where(Usuario.email == EMAIL)).one().password_hash
    # Otra contraseña en el .env no cambia la del ADMIN que ya existe.
    assert seed_admin(session, EMAIL, "otra-clave-distinta") is None
    usuarios = session.exec(select(Usuario).where(Usuario.email == EMAIL)).all()
    assert len(usuarios) == 1
    assert usuarios[0].password_hash == hash_original


def test_sin_variables_no_crea_nada(session):
    preparar(session)
    assert seed_admin(session, None, None) is None
    assert seed_admin(session, EMAIL, None) is None
    assert seed_admin(session, None, CLAVE) is None
    assert session.exec(select(Usuario)).all() == []


def test_contrasena_corta_no_lo_crea_y_no_la_muestra(session, caplog):
    preparar(session)
    with caplog.at_level(logging.INFO, logger="uvicorn.error"):
        assert seed_admin(session, EMAIL, "Qx7!") is None
    assert session.exec(select(Usuario)).all() == []
    assert "no se creó el ADMIN" in caplog.text
    assert "Qx7!" not in caplog.text  # RNF-01: la contraseña no aparece en el log
