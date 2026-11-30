import pytest

from repositories.database import url_con_psycopg


@pytest.mark.parametrize(
    "url",
    [
        "postgresql://usuario:clave@host.neon.tech/base?sslmode=require",
        "postgres://usuario:clave@host.neon.tech/base?sslmode=require",
    ],
)
def test_url_de_neon_usa_el_driver_psycopg(url):
    assert url_con_psycopg(url) == "postgresql+psycopg://usuario:clave@host.neon.tech/base?sslmode=require"


def test_url_con_driver_explicito_no_cambia():
    url = "postgresql+psycopg://herramientas:cambiame@db:5432/herramientas"
    assert url_con_psycopg(url) == url
