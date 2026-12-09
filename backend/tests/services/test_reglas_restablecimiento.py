# #129: reglas puras del link para restablecer la contraseña y el envío del email (RF-25).
import logging
from datetime import UTC, datetime, timedelta

from config import Settings
from services.reglas_restablecimiento import VIGENCIA, esta_vigente, hash_token, nuevo_token, texto_del_email
from utils.email import Email, EnviadorEmail

AHORA = datetime(2026, 12, 9, 12, 0, tzinfo=UTC)


def test_nuevo_token_aleatorio_con_su_hash():
    token, token_hash = nuevo_token()
    otro, _ = nuevo_token()
    assert token != otro and len(token) >= 40
    assert token_hash == hash_token(token) != token


def test_vigente_hasta_los_30_minutos():
    vence = AHORA + VIGENCIA
    assert VIGENCIA == timedelta(minutes=30)
    assert esta_vigente(vence, None, AHORA + timedelta(minutes=29))
    assert not esta_vigente(vence, None, vence)


def test_usado_no_esta_vigente():
    assert not esta_vigente(AHORA + VIGENCIA, AHORA, AHORA)


def test_fecha_sin_zona_de_la_base_se_toma_como_utc():
    vence_sin_zona = (AHORA + VIGENCIA).replace(tzinfo=None)
    assert esta_vigente(vence_sin_zona, None, AHORA)


def test_texto_del_email():
    texto = texto_del_email("Ana", "http://web/restablecer?token=abc")
    assert "Hola, Ana" in texto and "http://web/restablecer?token=abc" in texto and "30 minutos" in texto


EMAIL = Email("ana@example.org", "Asunto", "texto con un token secreto")


def settings(**valores) -> Settings:
    # Todo explícito: que no influya el .env de quien corre los tests.
    base = {"smtp_port": 587, "smtp_user": None, "smtp_password": None, "smtp_starttls": True}
    return Settings(jwt_secret_key="x", **(base | valores))


def test_sin_smtp_no_envia_y_avisa(caplog):
    caplog.set_level(logging.WARNING)
    EnviadorEmail(settings(smtp_host=None)).enviar(EMAIL)
    assert "falta SMTP_HOST" in caplog.text


class SMTPFalso:
    instancias = []

    def __init__(self, host, port, timeout):
        self.datos = {"host": host, "port": port}
        SMTPFalso.instancias.append(self)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def starttls(self):
        self.datos["tls"] = True

    def login(self, usuario, password):
        self.datos["login"] = (usuario, password)

    def send_message(self, mensaje):
        self.datos["mensaje"] = mensaje


def test_envia_por_smtp_con_tls_y_usuario(monkeypatch):
    monkeypatch.setattr("utils.email.smtplib.SMTP", SMTPFalso)
    EnviadorEmail(settings(smtp_host="smtp.example.org", smtp_user="u", smtp_password="p")).enviar(EMAIL)
    datos = SMTPFalso.instancias[-1].datos
    assert datos["host"] == "smtp.example.org" and datos["tls"] and datos["login"] == ("u", "p")
    assert datos["mensaje"]["To"] == "ana@example.org"


def test_mailpit_sin_tls_ni_usuario(monkeypatch):
    monkeypatch.setattr("utils.email.smtplib.SMTP", SMTPFalso)
    EnviadorEmail(settings(smtp_host="mailpit", smtp_port=1025, smtp_starttls=False)).enviar(EMAIL)
    datos = SMTPFalso.instancias[-1].datos
    assert datos["port"] == 1025 and "tls" not in datos and "login" not in datos


def test_si_falla_el_envio_lo_loguea_sin_el_texto(monkeypatch, caplog):
    def caido(*args, **kwargs):
        raise ConnectionRefusedError("sin servidor")

    monkeypatch.setattr("utils.email.smtplib.SMTP", caido)
    EnviadorEmail(settings(smtp_host="mailpit")).enviar(EMAIL)
    assert "ConnectionRefusedError" in caplog.text and "token secreto" not in caplog.text
