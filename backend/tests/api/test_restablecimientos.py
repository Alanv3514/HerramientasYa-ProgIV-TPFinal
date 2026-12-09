# #129: restablecer la contraseña por email y cambiarla desde Mi perfil (RF-25).
import logging
import re
from datetime import UTC, datetime, timedelta

import pytest
from sqlmodel import select

from api.restablecimientos import PEDIDO_RECIBIDO, get_intentos_restablecimiento
from dependencies import get_enviador
from main import app
from model.restablecimientos import TokenRestablecimiento
from model.usuarios import EstadoUsuario, Usuario
from services.intentos_login import IntentosLogin
from services.reglas_restablecimiento import LINK_INVALIDO
from tests.conftest import PASSWORD

EMAIL = "cliente@email.com"
NUEVA = "otra-clave-segura"


class EnviadorFalso:
    """Guarda los emails en vez de mandarlos."""

    def __init__(self):
        self.enviados = []

    def enviar(self, email):
        self.enviados.append(email)


@pytest.fixture(name="enviador")
def enviador_fixture(client, seed, monkeypatch):
    enviador = EnviadorFalso()
    monkeypatch.setitem(app.dependency_overrides, get_enviador, lambda: enviador)
    # Un contador nuevo por test: si no, los pedidos de un test cuentan en el siguiente.
    intentos = IntentosLogin()
    monkeypatch.setitem(app.dependency_overrides, get_intentos_restablecimiento, lambda: intentos)
    return enviador


def pedir_link(client, enviador, email=EMAIL) -> str:
    r = client.post("/auth/password/olvido", json={"email": email})
    assert r.status_code == 202, r.text
    return re.search(r"token=(\S+)", enviador.enviados[-1].texto).group(1)


def puede_entrar(client, password, email=EMAIL) -> bool:
    return client.post("/auth/login", json={"email": email, "password": password}).status_code == 200


def test_pedir_link_manda_el_email_y_guarda_solo_el_hash(client, session, enviador):
    token = pedir_link(client, enviador)
    email = enviador.enviados[0]
    assert email.destino == EMAIL
    assert "http://localhost:5174/restablecer?token=" in email.texto
    guardado = session.exec(select(TokenRestablecimiento)).one()
    assert guardado.token_hash != token and len(guardado.token_hash) == 64
    assert guardado.vence_en.replace(tzinfo=UTC) - datetime.now(UTC) <= timedelta(minutes=30)


@pytest.mark.parametrize("email", ["nadie@example.org", "otro-que-no-existe@example.org"])
def test_misma_respuesta_si_el_email_no_existe(client, enviador, email):
    r = client.post("/auth/password/olvido", json={"email": email})
    assert (r.status_code, r.json()) == (202, {"msg": PEDIDO_RECIBIDO})
    assert enviador.enviados == []


def test_suspendido_no_recibe_el_link(client, session, enviador):
    usuario = session.exec(select(Usuario).where(Usuario.email == EMAIL)).one()
    usuario.estado = EstadoUsuario.SUSPENDIDO
    session.commit()
    r = client.post("/auth/password/olvido", json={"email": EMAIL})
    assert (r.status_code, r.json()) == (202, {"msg": PEDIDO_RECIBIDO})
    assert enviador.enviados == []


def test_restablecer_cambia_la_contrasena_y_entra(client, enviador):
    token = pedir_link(client, enviador)
    r = client.post("/auth/password/restablecer", json={"token": token, "password": NUEVA})
    assert r.status_code == 200, r.text
    assert client.get("/me", headers={"Authorization": f"Bearer {r.json()['token']}"}).json()["email"] == EMAIL
    assert puede_entrar(client, NUEVA)
    assert not puede_entrar(client, PASSWORD)


def test_el_link_sirve_una_sola_vez(client, enviador):
    token = pedir_link(client, enviador)
    assert client.post("/auth/password/restablecer", json={"token": token, "password": NUEVA}).status_code == 200
    r = client.post("/auth/password/restablecer", json={"token": token, "password": "tercera-clave"})
    assert (r.status_code, r.json()["detail"]) == (400, LINK_INVALIDO)
    assert puede_entrar(client, NUEVA)


def test_usar_un_link_invalida_los_anteriores(client, enviador):
    viejo = pedir_link(client, enviador)
    nuevo = pedir_link(client, enviador)
    assert client.post("/auth/password/restablecer", json={"token": nuevo, "password": NUEVA}).status_code == 200
    assert client.post("/auth/password/restablecer", json={"token": viejo, "password": NUEVA}).status_code == 400


def test_link_inventado(client, enviador):
    r = client.post("/auth/password/restablecer", json={"token": "no-existe", "password": NUEVA})
    assert (r.status_code, r.json()["detail"]) == (400, LINK_INVALIDO)


def test_link_vencido(client, session, enviador):
    token = pedir_link(client, enviador)
    guardado = session.exec(select(TokenRestablecimiento)).one()
    guardado.vence_en = datetime.now(UTC) - timedelta(seconds=1)
    session.commit()
    r = client.post("/auth/password/restablecer", json={"token": token, "password": NUEVA})
    assert (r.status_code, r.json()["detail"]) == (400, LINK_INVALIDO)
    assert puede_entrar(client, PASSWORD)


def test_suspendido_despues_del_email_no_cambia_ni_entra(client, session, enviador):
    token = pedir_link(client, enviador)
    usuario = session.exec(select(Usuario).where(Usuario.email == EMAIL)).one()
    usuario.estado = EstadoUsuario.SUSPENDIDO
    session.commit()
    r = client.post("/auth/password/restablecer", json={"token": token, "password": NUEVA})
    assert (r.status_code, r.json()["detail"]) == (403, "Tu cuenta está suspendida")
    assert client.post("/auth/login", json={"email": EMAIL, "password": PASSWORD}).status_code == 403  # RF-02


def test_pendiente_puede_restablecer(client, enviador):
    token = pedir_link(client, enviador, "pendiente@email.com")
    assert client.post("/auth/password/restablecer", json={"token": token, "password": NUEVA}).status_code == 200


@pytest.mark.parametrize("password", ["corta", "ñ" * 37])
def test_contrasena_nueva_invalida_sin_eco(client, enviador, password):
    token = pedir_link(client, enviador)
    r = client.post("/auth/password/restablecer", json={"token": token, "password": password})
    assert r.status_code == 422
    assert password not in r.text and token not in r.text  # RNF-01


def test_limite_de_pedidos(client, enviador):
    codigos = [client.post("/auth/password/olvido", json={"email": EMAIL}).status_code for _ in range(6)]
    assert codigos == [202, 202, 202, 202, 429, 429]
    assert len(enviador.enviados) == 4


def test_ni_token_ni_contrasena_en_los_logs(client, enviador, caplog):
    caplog.set_level(logging.DEBUG)
    token = pedir_link(client, enviador)
    client.post("/auth/password/restablecer", json={"token": token, "password": NUEVA})
    assert token not in caplog.text and NUEVA not in caplog.text


# Cambiar la contraseña desde Mi perfil


def test_cambiar_contrasena(client, cliente):
    r = client.put("/me/password", headers=cliente, json={"actual": PASSWORD, "nueva": NUEVA})
    assert r.status_code == 204, r.text
    assert puede_entrar(client, NUEVA)
    assert not puede_entrar(client, PASSWORD)


def test_cambiar_con_la_actual_incorrecta(client, cliente):
    r = client.put("/me/password", headers=cliente, json={"actual": "no-es-esta", "nueva": NUEVA})
    assert (r.status_code, r.json()["detail"]) == (400, "La contraseña actual no es correcta")
    assert puede_entrar(client, PASSWORD)


def test_cambiar_con_una_nueva_corta_sin_eco(client, cliente):
    r = client.put("/me/password", headers=cliente, json={"actual": PASSWORD, "nueva": "corta"})
    assert r.status_code == 422
    assert PASSWORD not in r.text and "corta" not in r.text


def test_cambiar_sin_token(client, seed):
    assert client.put("/me/password", json={"actual": PASSWORD, "nueva": NUEVA}).status_code == 401
