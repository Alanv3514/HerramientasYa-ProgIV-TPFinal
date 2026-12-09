from functools import lru_cache

from pydantic import EmailStr, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # El .env está en la raíz del repo: main.py lo carga con load_dotenv(), que lo busca hacia arriba.
    # env_file solo sirve si alguien corre el backend con un .env propio en backend/.
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    jwt_secret_key: str  # RNF-02: sin valor por defecto
    jwt_expire_minutes: int = 30
    cors_origin: str = "http://localhost:5174"  # RNF-05
    seed_demo: bool = False  # datos de prueba, con un ADMIN de contraseña conocida: solo para local y la mesa
    # #132: el ADMIN por defecto. Sin estas dos, no se crea; SecretStr evita que la contraseña salga en un print.
    admin_email: EmailStr | None = None
    admin_password: SecretStr | None = None
    # #129: el email para restablecer la contraseña. Sin SMTP_HOST no se envía (queda un aviso en el log).
    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_user: str | None = None
    smtp_password: SecretStr | None = None
    smtp_starttls: bool = True  # Mailpit no usa TLS: SMTP_STARTTLS=false
    smtp_from: str = "Herramientas Ya <no-responder@herramientasya.local>"
    web_url: str = "http://localhost:5174"  # dónde está el frontend: arma el link del email


@lru_cache
def get_settings() -> Settings:
    return Settings()  # falla al iniciar si falta JWT_SECRET_KEY: mejor que firmar con una clave vacía
