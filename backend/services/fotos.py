from abc import ABC, abstractmethod
from uuid import uuid4

from dependencies import FotoRepositoryDep, HerramientaRepositoryDep
from model.herramientas import FotoHerramienta
from services.archivos import tipo_de_imagen  # el tipo por el contenido, compartido con la constancia (#130)
from services.errores import NoEncontradoError, NoEsDuenioError, ReglaDeNegocioError

MAX_BYTES = 2 * 1024 * 1024  # RNF-04: 2 MB por foto
MAX_FOTOS = 3  # RF-08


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
