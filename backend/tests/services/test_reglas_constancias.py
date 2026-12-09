# #130: reglas puras de la constancia, sin base ni HTTP.
import pytest

from services.archivos import tipo_de_documento
from services.errores import ReglaDeNegocioError
from services.reglas_constancias import MAX_BYTES, nueva_constancia


@pytest.mark.parametrize(
    ("inicio", "esperado"),
    [
        (b"%PDF-1.7", ("application/pdf", "pdf")),
        (b"\xff\xd8\xff\xe0", ("image/jpeg", "jpg")),
        (b"RIFF0000WEBPVP8 ", ("image/webp", "webp")),
        (b"MZ un ejecutable", None),
        (b"<html>", None),
    ],
)
def test_tipo_por_el_contenido(inicio, esperado):
    assert tipo_de_documento(inicio) == esperado


def test_nueva_constancia_genera_el_nombre():
    constancia = nueva_constancia(7, b"%PDF-1.4 x")
    assert constancia.usuario_id == 7
    assert constancia.archivo.endswith(".pdf") and len(constancia.archivo) == 36  # uuid de 32 + ".pdf"
    assert constancia.motivo_rechazo is None


@pytest.mark.parametrize("datos", [b"", b"no es un pdf", b"%PDF-" + b"x" * MAX_BYTES])
def test_nueva_constancia_rechaza(datos):
    with pytest.raises(ReglaDeNegocioError):
        nueva_constancia(1, datos)
