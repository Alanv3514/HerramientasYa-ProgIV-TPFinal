from abc import ABC, abstractmethod

from dependencies import TransicionRepositoryDep
from model.alquileres import EstadoAlquiler as E
from services.alquileres import OCUPADOS
from services.errores import ConflictoError, NoEncontradoError, NoEsDuenioError, ReglaDeNegocioError

ORIGENES = {
    E.CONFIRMADO: (E.SOLICITADO,),
    E.RECHAZADO: (E.SOLICITADO,),
    E.EN_CURSO: (E.CONFIRMADO,),
    E.CANCELADO: (E.SOLICITADO, E.CONFIRMADO),
}


class TransicionServiceInterface(ABC):
    @abstractmethod
    def cambiar_estado(self, alquiler_id: int, usuario_id: int, nuevo: E) -> None: ...


class TransicionService(TransicionServiceInterface):
    def __init__(self, repo: TransicionRepositoryDep):
        self.repo = repo

    def cambiar_estado(self, alquiler_id: int, usuario_id: int, nuevo: E) -> None:
        resultado = self.repo.para_transicion(alquiler_id)
        if resultado is None:
            raise NoEncontradoError("Alquiler no encontrado")
        alquiler, propietario_id = resultado
        responsable = alquiler.cliente_id if nuevo == E.CANCELADO else propietario_id
        if usuario_id != responsable:
            raise NoEsDuenioError("No podés realizar esta acción sobre el alquiler")
        if alquiler.estado not in ORIGENES[nuevo]:
            raise ReglaDeNegocioError(f"No se puede pasar de {alquiler.estado.value} a {nuevo.value}")
        if nuevo == E.CONFIRMADO:
            rango = (alquiler.herramienta_id, alquiler.fecha_inicio, alquiler.fecha_fin)
            if self.repo.superpuestos(*rango, OCUPADOS):
                raise ConflictoError("Ya existe un alquiler que ocupa esas fechas")
            for otra in self.repo.superpuestos(*rango, (E.SOLICITADO,)):
                if otra.id != alquiler.id:
                    otra.estado = E.RECHAZADO
                    self.repo.registrar_estado(otra, E.SOLICITADO, usuario_id)
        anterior = alquiler.estado
        alquiler.estado = nuevo
        self.repo.registrar_estado(alquiler, anterior, usuario_id)
        self.repo.confirmar_cambios()
