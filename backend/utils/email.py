# #129: envío de emails por SMTP. En local, Mailpit (docker-compose); en producción, un SMTP real.
import logging
import smtplib
from dataclasses import dataclass
from email.message import EmailMessage

from config import Settings

logger = logging.getLogger("uvicorn.error")


@dataclass
class Email:
    destino: str
    asunto: str
    texto: str


class EnviadorEmail:
    def __init__(self, settings: Settings):
        self.settings = settings

    def enviar(self, email: Email) -> None:
        s = self.settings
        if not s.smtp_host:
            logger.warning("No se envió un email: falta SMTP_HOST en el .env")
            return
        mensaje = EmailMessage()
        mensaje["From"] = s.smtp_from
        mensaje["To"] = email.destino
        mensaje["Subject"] = email.asunto
        mensaje.set_content(email.texto)
        try:
            with smtplib.SMTP(s.smtp_host, s.smtp_port, timeout=10) as smtp:
                if s.smtp_starttls:
                    smtp.starttls()  # cifra la conexión antes de mandar el usuario y la contraseña
                if s.smtp_user and s.smtp_password:
                    smtp.login(s.smtp_user, s.smtp_password.get_secret_value())
                smtp.send_message(mensaje)
        except (OSError, smtplib.SMTPException) as error:
            # Sin el texto del email: lleva el link con el token (RNF-01).
            logger.error("No se pudo enviar un email: %s", type(error).__name__)
