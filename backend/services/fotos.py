from abc import ABC, abstractmethod
from uuid import uuid4

from dependencies import FotoRepositoryDep, HerramientaRepositoryDep
from model.herramientas import FotoHerramienta
from services.errores import NoEncontradoError, NoEsDuenioError, ReglaDeNegocioError

MAX_BYTES = 2 * 1024 * 1024  # RNF-04: 2 MB por foto
MAX_FOTOS = 3  # RF-08

# Los primeros bytes de cada formato. La extensión del nombre no prueba nada: cualquiera la cambia.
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


class FotoServiceInterface(ABC):
    @abstractmethod
    def subir(self, herramienta_id: int, usuario_id: int, datos: bytes) -> FotoHerramienta: ...

    @abstractmethod
    def borrar(self, herramienta_id: int, foto_id: int, usuario_id: int) -> None: ...

    @abstractmethod
    def obtener(self, archivo: str) -> FotoHerramienta: ...


class FotoService(FotoServiceInterface):
    def __init__(self, repo: FotoRepositoryDep, herramientas: HerramientaRepositoryDep):
        self.repo = repo
        self.herramientas = herramientas

    def _validar_duenio(self, herramienta_id: int, usuario_id: int) -> None:
        herramienta = self.herramientas.get_by_id(herramienta_id)
        if herramienta is None:
            raise NoEncontradoError("Herramienta no encontrada")
        if herramienta.propietario_id != usuario_id:  # RNF-03
            raise NoEsDuenioError("Solo el propietario puede cambiar las fotos de esta herramienta")

    def subir(self, herramienta_id: int, usuario_id: int, datos: bytes) -> FotoHerramienta:
        self._validar_duenio(herramienta_id, usuario_id)
        if len(datos) > MAX_BYTES:
            raise ReglaDeNegocioError("La foto supera los 2 MB")
        tipo = tipo_de_imagen(datos)
        if tipo is None:
            raise ReglaDeNegocioError("Solo se aceptan fotos JPG, PNG o WEBP")
        if self.repo.contar(herramienta_id) >= MAX_FOTOS:
            raise ReglaDeNegocioError(f"Una herramienta puede tener hasta {MAX_FOTOS} fotos")
        mime, extension = tipo
        return self.repo.create_foto(
            FotoHerramienta(
                herramienta_id=herramienta_id,
                archivo=f"{uuid4().hex}.{extension}",  # nunca el nombre que mandó el usuario
                tipo=mime,
                orden=self.repo.siguiente_orden(herramienta_id),
                datos=datos,
            )
        )

    def borrar(self, herramienta_id: int, foto_id: int, usuario_id: int) -> None:
        self._validar_duenio(herramienta_id, usuario_id)
        foto = self.repo.get_by_id(foto_id)
        if foto is None or foto.herramienta_id != herramienta_id:
            raise NoEncontradoError("Foto no encontrada")
        self.repo.delete_foto(foto)

    def obtener(self, archivo: str) -> FotoHerramienta:
        foto = self.repo.get_by_archivo(archivo)
        if foto is None:
            raise NoEncontradoError("Foto no encontrada")
        return foto
