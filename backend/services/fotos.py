from abc import ABC, abstractmethod

from dependencies import FotoRepositoryDep, HerramientaRepositoryDep
from model.herramientas import FotoHerramienta
from services.errores import NoEncontradoError, NoEsDuenioError, ReglaDeNegocioError
from services.reglas_fotos import MAX_FOTOS, nueva_foto, validar_borrado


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
        foto = nueva_foto(datos, self.repo.siguiente_orden(herramienta_id))  # RNF-04: tamaño y tipo
        if self.repo.contar(herramienta_id) >= MAX_FOTOS:
            raise ReglaDeNegocioError(f"Una herramienta puede tener hasta {MAX_FOTOS} fotos")
        foto.herramienta_id = herramienta_id
        return self.repo.create_foto(foto)

    def borrar(self, herramienta_id: int, foto_id: int, usuario_id: int) -> None:
        self._validar_duenio(herramienta_id, usuario_id)
        foto = self.repo.get_by_id(foto_id)
        if foto is None or foto.herramienta_id != herramienta_id:
            raise NoEncontradoError("Foto no encontrada")
        validar_borrado(self.repo.contar(herramienta_id))  # #143: nunca la única
        self.repo.delete_foto(foto)

    def obtener(self, archivo: str) -> FotoHerramienta:
        foto = self.repo.get_by_archivo(archivo)
        if foto is None:
            raise NoEncontradoError("Foto no encontrada")
        return foto
