# Qué es un archivo según sus primeros bytes (RNF-04). Funciones puras: las usan las fotos y la constancia.
# La extensión del nombre no prueba nada: cualquiera la cambia.

FIRMAS = [
    (b"\xff\xd8\xff", "image/jpeg", "jpg"),
    (b"\x89PNG\r\n\x1a\n", "image/png", "png"),
]


def tipo_de_imagen(datos: bytes) -> tuple[str, str] | None:
    """RNF-04: el tipo real por el contenido del archivo, o None si no es JPG, PNG ni WEBP."""
    for firma, tipo, extension in FIRMAS:
        if datos.startswith(firma):
            return tipo, extension
    if datos[:4] == b"RIFF" and datos[8:12] == b"WEBP":
        return "image/webp", "webp"
    return None


def tipo_de_documento(datos: bytes) -> tuple[str, str] | None:
    """#130: PDF, JPG, PNG o WEBP según el contenido, o None si es otra cosa."""
    if datos.startswith(b"%PDF-"):
        return "application/pdf", "pdf"
    return tipo_de_imagen(datos)
