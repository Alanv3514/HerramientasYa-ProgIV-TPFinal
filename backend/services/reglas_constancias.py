# #130: reglas de la constancia de alumno regular o de egreso. Funciones puras, sin base (RF-01, RNF-04).
from uuid import uuid4

from model.constancias import Constancia
from services.archivos import tipo_de_documento
from services.errores import ReglaDeNegocioError

MAX_BYTES = 10 * 1024 * 1024  # el mismo límite que las fotos (RNF-04)


def nueva_constancia(usuario_id: int | None, datos: bytes) -> Constancia:
    """Valida el archivo y arma la constancia. La usan el registro y la carga desde Mi perfil."""
    if not datos:
        raise ReglaDeNegocioError("Subí la constancia de alumno regular o de egreso")
    if len(datos) > MAX_BYTES:
        raise ReglaDeNegocioError("La constancia supera los 10 MB")
    tipo = tipo_de_documento(datos)
    if tipo is None:
        raise ReglaDeNegocioError("La constancia tiene que ser un PDF o una imagen JPG, PNG o WEBP")
    mime, extension = tipo
    # Un nombre generado por el sistema, nunca el que mandó el usuario (RNF-04).
    return Constancia(usuario_id=usuario_id, archivo=f"{uuid4().hex}.{extension}", tipo=mime, datos=datos)
