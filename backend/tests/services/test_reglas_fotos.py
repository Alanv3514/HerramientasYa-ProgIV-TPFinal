# #143: reglas puras de las fotos, sin base ni HTTP (RF-08, RNF-04).
import pytest

from services.errores import ConflictoError, ReglaDeNegocioError
from services.reglas_fotos import MAX_BYTES, fotos_para_publicar, nueva_foto, validar_borrado

JPG = b"\xff\xd8\xff\xe0" + b"0" * 10
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 10


def test_nueva_foto_genera_el_nombre_y_guarda_el_tipo():
    foto = nueva_foto(PNG, orden=2)
    assert foto.archivo.endswith(".png") and len(foto.archivo) == 36  # uuid de 32 + ".png"
    assert foto.tipo == "image/png"
    assert foto.orden == 2


@pytest.mark.parametrize(
    ("datos", "mensaje"),
    [
        (b"no soy una foto", "Solo se aceptan fotos JPG, PNG o WEBP"),
        (JPG + b"0" * MAX_BYTES, "La foto supera los 10 MB"),
    ],
)
def test_nueva_foto_rechaza(datos, mensaje):
    with pytest.raises(ReglaDeNegocioError, match=mensaje):
        nueva_foto(datos, orden=1)


def test_fotos_para_publicar_las_ordena():
    assert [f.orden for f in fotos_para_publicar([JPG, PNG, JPG])] == [1, 2, 3]


@pytest.mark.parametrize("archivos", [[], [JPG] * 4, [JPG, b"no soy una foto"]])
def test_fotos_para_publicar_rechaza(archivos):
    with pytest.raises(ReglaDeNegocioError):
        fotos_para_publicar(archivos)


@pytest.mark.parametrize(("cantidad", "se_puede"), [(0, False), (1, False), (2, True), (3, True)])
def test_validar_borrado_nunca_la_unica(cantidad, se_puede):
    if se_puede:
        validar_borrado(cantidad)
    else:
        with pytest.raises(ConflictoError):
            validar_borrado(cantidad)
