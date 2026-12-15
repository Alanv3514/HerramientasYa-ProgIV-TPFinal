# Reglas de las fotos de una herramienta. Funciones puras, sin base (RF-08, RNF-04).
from collections.abc import Sequence
from uuid import uuid4

from model.herramientas import FotoHerramienta
from services.archivos import tipo_de_imagen
from services.errores import ConflictoError, ReglaDeNegocioError

MAX_BYTES = 10 * 1024 * 1024  # RNF-04: 10 MB por foto
MIN_FOTOS = 1  # RF-08: se publica con al menos una (#143)
MAX_FOTOS = 3  # RF-08


def nueva_foto(datos: bytes, orden: int) -> FotoHerramienta:
    """Valida el archivo y arma la foto, todavía sin herramienta. La usan el alta y la carga desde la edición."""
    if len(datos) > MAX_BYTES:
        raise ReglaDeNegocioError("La foto supera los 10 MB")
    tipo = tipo_de_imagen(datos)  # por el contenido, no por la extensión
    if tipo is None:
        raise ReglaDeNegocioError("Solo se aceptan fotos JPG, PNG o WEBP")
    mime, extension = tipo
    # Un nombre generado por el sistema, nunca el que mandó el usuario (RNF-04).
    return FotoHerramienta(archivo=f"{uuid4().hex}.{extension}", tipo=mime, orden=orden, datos=datos)


def fotos_para_publicar(archivos: Sequence[bytes]) -> list[FotoHerramienta]:
    """#143: al publicar, de 1 a 3 fotos, todas válidas. Si una falla, no se publica nada."""
    if not MIN_FOTOS <= len(archivos) <= MAX_FOTOS:
        raise ReglaDeNegocioError(f"Subí de {MIN_FOTOS} a {MAX_FOTOS} fotos de la herramienta")
    return [nueva_foto(datos, orden) for orden, datos in enumerate(archivos, start=1)]


def validar_borrado(cantidad_actual: int) -> None:
    """#143: no se borra la única foto; para cambiarla, primero se sube otra."""
    if cantidad_actual <= MIN_FOTOS:
        raise ConflictoError("La herramienta tiene que tener al menos una foto. Subí otra antes de borrar esta.")
