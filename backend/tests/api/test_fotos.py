import pytest

from services.archivos import tipo_de_imagen
from services.reglas_fotos import MAX_BYTES
from tests.api.test_herramientas import datos, post_herramienta, preparar

# Basta con la firma del formato: el servicio mira los primeros bytes, no si la imagen se puede dibujar.
JPG = b"\xff\xd8\xff\xe0" + b"0" * 100
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 100
WEBP = b"RIFF\x00\x00\x00\x00WEBPVP8 " + b"0" * 100


@pytest.fixture
def herramienta_id(client, admin, propietario) -> int:
    categoria_id, carreras = preparar(client, admin)
    return post_herramienta(client, propietario, datos(categoria_id, carreras)).json()["id"]


def subir(client, headers, herramienta_id, contenido=JPG, nombre="foto.jpg"):
    return client.post(f"/herramientas/{herramienta_id}/fotos", headers=headers, files={"archivo": (nombre, contenido)})


@pytest.mark.parametrize(
    ("contenido", "esperado"),
    [(JPG, ("image/jpeg", "jpg")), (PNG, ("image/png", "png")), (WEBP, ("image/webp", "webp")),
     (b"hola, soy un texto", None), (b"GIF89a", None), (b"", None)],
)
def test_tipo_de_imagen_mira_el_contenido(contenido, esperado):
    assert tipo_de_imagen(contenido) == esperado


@pytest.mark.parametrize(("contenido", "tipo"), [(JPG, "image/jpeg"), (PNG, "image/png"), (WEBP, "image/webp")])
def test_subir_y_ver_una_foto(client, propietario, herramienta_id, contenido, tipo):
    respuesta = subir(client, propietario, herramienta_id, contenido, nombre="../../etc/passwd.jpg")
    assert respuesta.status_code == 201
    url = respuesta.json()["url"]
    assert url.startswith("/fotos/") and "passwd" not in url  # RNF-04: nunca el nombre original

    foto = client.get(url)  # pública, sin token
    assert foto.status_code == 200
    assert foto.content == contenido
    assert foto.headers["content-type"] == tipo


def urls_de(client, herramienta_id) -> list[str]:
    return [f["url"] for f in client.get(f"/herramientas/{herramienta_id}").json()["fotos"]]


def test_las_fotos_aparecen_en_catalogo_detalle_y_mis_herramientas(client, propietario, herramienta_id):
    # #143: la primera llegó con el alta; las otras se suman desde la edición.
    nuevas = [subir(client, propietario, herramienta_id).json()["url"] for _ in range(2)]
    urls = urls_de(client, herramienta_id)
    assert urls[1:] == nuevas
    assert len(urls) == 3
    assert [f["url"] for f in client.get("/herramientas").json()[0]["fotos"]] == urls  # en el orden en que se subieron
    assert [f["url"] for f in client.get(f"/herramientas/{herramienta_id}").json()["fotos"]] == urls
    assert [f["url"] for f in client.get("/me/herramientas", headers=propietario).json()[0]["fotos"]] == urls


def test_un_texto_con_extension_jpg_se_rechaza(client, propietario, herramienta_id):
    respuesta = subir(client, propietario, herramienta_id, b"no soy una imagen", nombre="foto.jpg")
    assert respuesta.status_code == 400
    assert respuesta.json() == {"detail": "Solo se aceptan fotos JPG, PNG o WEBP"}


def test_una_foto_de_mas_de_2_mb_se_rechaza(client, propietario, herramienta_id):
    respuesta = subir(client, propietario, herramienta_id, JPG + b"0" * MAX_BYTES)
    assert respuesta.status_code == 400
    assert respuesta.json() == {"detail": "La foto supera los 10 MB"}


def test_la_cuarta_foto_se_rechaza(client, propietario, herramienta_id):
    for _ in range(2):  # más la del alta, 3
        assert subir(client, propietario, herramienta_id).status_code == 201
    respuesta = subir(client, propietario, herramienta_id)
    assert respuesta.status_code == 400
    assert respuesta.json() == {"detail": "Una herramienta puede tener hasta 3 fotos"}


def test_solo_el_duenio_cambia_las_fotos(client, propietario, otro_propietario, cliente, herramienta_id):
    assert subir(client, {}, herramienta_id).status_code == 401
    assert subir(client, cliente, herramienta_id).status_code == 403  # sin el permiso de publicar
    assert subir(client, otro_propietario, herramienta_id).status_code == 403  # RNF-03

    foto_id = subir(client, propietario, herramienta_id).json()["id"]
    assert client.delete(f"/herramientas/{herramienta_id}/fotos/{foto_id}", headers=otro_propietario).status_code == 403


def test_borrar_una_foto(client, propietario, herramienta_id):
    [primera] = urls_de(client, herramienta_id)
    foto = subir(client, propietario, herramienta_id).json()
    assert client.delete(f"/herramientas/{herramienta_id}/fotos/{foto['id']}", headers=propietario).status_code == 204
    assert client.get(foto["url"]).status_code == 404
    assert urls_de(client, herramienta_id) == [primera]
    assert client.delete(f"/herramientas/{herramienta_id}/fotos/{foto['id']}", headers=propietario).status_code == 404


def test_no_se_borra_la_unica_foto(client, propietario, herramienta_id):
    # #143: RF-08, al menos una. Para cambiarla, primero se sube otra.
    [unica] = client.get(f"/herramientas/{herramienta_id}").json()["fotos"]
    respuesta = client.delete(f"/herramientas/{herramienta_id}/fotos/{unica['id']}", headers=propietario)
    assert respuesta.status_code == 409
    assert respuesta.json()["detail"].startswith("La herramienta tiene que tener al menos una foto")
    assert urls_de(client, herramienta_id) == [unica["url"]]


def test_herramienta_inexistente_devuelve_404(client, propietario, seed):
    assert subir(client, propietario, 999).status_code == 404
    assert client.get("/fotos/no-existe.jpg").status_code == 404


def test_cuenta_no_validada_no_sube_fotos(client, propietario_pendiente, herramienta_id):
    assert subir(client, propietario_pendiente, herramienta_id).status_code == 403  # RN-10
