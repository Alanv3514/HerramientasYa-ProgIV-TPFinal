# #129: reglas del link para restablecer la contraseña (RF-25). Funciones puras, sin base.
import hashlib
import secrets
from datetime import UTC, datetime, timedelta

VIGENCIA = timedelta(minutes=30)
LINK_INVALIDO = "El link no es válido o ya venció. Pedí uno nuevo."


def hash_token(token: str) -> str:
    # SHA-256 y no bcrypt: el token es aleatorio de 256 bits, no se puede adivinar probando, y un hash
    # fijo permite buscarlo en la base. Si alguien lee la tabla, no tiene el token para usarlo.
    return hashlib.sha256(token.encode()).hexdigest()


def nuevo_token() -> tuple[str, str]:
    """El token para el link y su hash para la base."""
    token = secrets.token_urlsafe(32)
    return token, hash_token(token)


def con_zona(momento: datetime) -> datetime:
    # SQLite y Postgres (sin zona) devuelven la fecha sin zona; la guardamos siempre en UTC.
    return momento if momento.tzinfo else momento.replace(tzinfo=UTC)


def esta_vigente(vence_en: datetime, usado_en: datetime | None, ahora: datetime) -> bool:
    return usado_en is None and con_zona(ahora) < con_zona(vence_en)


def texto_del_email(nombre: str, link: str) -> str:
    return (
        f"Hola, {nombre}:\n\n"
        "Pediste restablecer tu contraseña de Herramientas Ya. Para elegir una nueva, abrí este link:\n\n"
        f"{link}\n\n"
        f"Vence en {int(VIGENCIA.total_seconds() // 60)} minutos y sirve una sola vez.\n"
        "Si no lo pediste, ignorá este email: tu contraseña no cambia.\n"
    )
