# Un PDF mínimo de una página con texto, sin librerías. Solo lo usa el seed de demo (#130), para que
# el usuario pendiente tenga una constancia que el ADMIN pueda abrir en la mesa.


def _escapar(texto: str) -> str:
    # En un PDF, los paréntesis y la barra invertida van escapados dentro de un texto.
    return texto.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def pdf_con_texto(lineas: list[str]) -> bytes:
    contenido = "BT /F1 14 Tf 72 760 Td 18 TL " + " ".join(f"({_escapar(linea)}) '" for linea in lineas) + " ET"
    flujo = contenido.encode("latin-1")
    objetos = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R"
        b" /Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length " + str(len(flujo)).encode() + b" >>\nstream\n" + flujo + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
    ]
    salida = b"%PDF-1.4\n"
    posiciones = []
    for numero, objeto in enumerate(objetos, start=1):
        posiciones.append(len(salida))  # la tabla xref guarda dónde empieza cada objeto
        salida += f"{numero} 0 obj\n".encode() + objeto + b"\nendobj\n"
    inicio_xref = len(salida)
    salida += f"xref\n0 {len(objetos) + 1}\n0000000000 65535 f \n".encode()
    salida += b"".join(f"{p:010d} 00000 n \n".encode() for p in posiciones)
    salida += f"trailer\n<< /Size {len(objetos) + 1} /Root 1 0 R >>\nstartxref\n{inicio_xref}\n%%EOF\n".encode()
    return salida
