from fastapi.routing import APIRoute

from api.login import get_intentos
from config import get_settings
from main import app
from services.intentos_login import IntentosLogin


def test_login_limita_quinto_fallo_y_expira(client, monkeypatch):
    tiempo = [0]
    intentos = IntentosLogin(lambda: tiempo[0])
    monkeypatch.setitem(app.dependency_overrides, get_intentos, lambda: intentos)
    datos = {"email": "inexistente@example.org", "password": "incorrecta"}
    for esperado in (401, 401, 401, 401, 429, 429):
        assert client.post("/auth/login", json=datos).status_code == esperado
    assert not intentos.bloqueada("otra-ip")
    tiempo[0] = 900
    assert client.post("/auth/login", json=datos).status_code == 401


def test_cors_solo_origen_configurado(client):
    permitido = get_settings().cors_origin
    for origen, codigo in [(permitido, 200), ("https://ajeno.example", 400)]:
        r = client.options("/auth/login", headers={"Origin": origen, "Access-Control-Request-Method": "POST"})
        assert r.status_code == codigo
        assert r.headers.get("access-control-allow-origin") == (permitido if codigo == 200 else None)


def rutas_api(routes):
    for ruta in routes:
        if isinstance(ruta, APIRoute):
            yield ruta
        elif hasattr(ruta, "original_router"):
            yield from rutas_api(ruta.original_router.routes)


def test_rutas_privadas_marcadas():
    publicas = {
        ("GET", "/health"),
        ("POST", "/auth/login"),
        ("POST", "/auth/register"),
        ("POST", "/auth/password/olvido"),  # #129: quien olvidó la contraseña no tiene token
        ("POST", "/auth/password/restablecer"),
        ("GET", "/carreras"),
        ("GET", "/categorias"),
        ("GET", "/herramientas"),
        ("GET", "/herramientas/{herramienta_id}"),
        ("GET", "/usuarios/{usuario_id}/reputacion"),
        ("GET", "/fotos/{archivo}"),
    }
    observadas = set()
    for ruta in rutas_api(app.routes):
        for metodo in ruta.methods:
            clave = (metodo, ruta.path)
            if clave in publicas:
                observadas.add(clave)
            else:
                assert getattr(ruta.endpoint, "__protected__", False), clave
    assert observadas == publicas


def dependencias(dependant):
    for dependencia in dependant.dependencies:
        yield dependencia
        yield from dependencias(dependencia)


def test_rutas_privadas_sin_permiso_son_las_de_datos_propios():
    # #124: toda ruta privada declara su permiso, salvo las que operan sobre los datos de quien llama.
    # Valen para cualquier usuario con sesión y el servicio filtra por el usuario del token (RNF-03).
    propias = {
        ("GET", "/me"),
        ("PATCH", "/me"),
        ("POST", "/me/roles"),
        ("PUT", "/me/password"),
        ("GET", "/me/constancia"),
        ("PUT", "/me/constancia"),
        ("GET", "/me/historial"),
        ("GET", "/alquileres"),  # los míos, como cliente o como propietario
        ("GET", "/alquileres/{alquiler_id}"),  # solo las partes: NoEsDuenioError
    }
    sin_permiso = set()
    for ruta in rutas_api(app.routes):
        if not getattr(ruta.endpoint, "__protected__", False):
            continue
        nombres = {getattr(d.call, "__qualname__", "") for d in dependencias(ruta.dependant)}
        if not any(n.startswith("permission_check") for n in nombres):
            sin_permiso |= {(metodo, ruta.path) for metodo in ruta.methods}
    assert sin_permiso == propias


def test_respuestas_de_usuario_sin_hash(client, admin):
    for ruta in ["/me", "/usuarios", "/users"]:
        r = client.get(ruta, headers=admin)
        assert r.status_code == 200
        assert "password_hash" not in r.text
