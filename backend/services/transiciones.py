from abc import ABC, abstractmethod

from dependencies import TransicionRepositoryDep
from model.alquileres import OCUPADOS, Alquiler
from model.alquileres import EstadoAlquiler as E
from services.errores import ConflictoError, NoEncontradoError, NoEsDuenioError, ReglaDeNegocioError
from services.reglas_alquileres import ResultadoRecargo, calcular_recargo
from utils.fechas import fecha_de_hoy

ORIGENES = {
    E.CONFIRMADO: (E.SOLICITADO,),
    E.RECHAZADO: (E.SOLICITADO,),
    E.EN_CURSO: (E.CONFIRMADO,),
    E.FINALIZADO: (E.EN_CURSO,),
    E.CANCELADO: (E.SOLICITADO, E.CONFIRMADO),
}


class TransicionServiceInterface(ABC):
    @abstractmethod
    def devolver(self, alquiler_id: int, usuario_id: int) -> ResultadoRecargo: ...

    @abstractmethod
    def cambiar_estado(self, alquiler_id: int, usuario_id: int, nuevo: E) -> None: ...


class TransicionService(TransicionServiceInterface):
    def __init__(self, repo: TransicionRepositoryDep):
        self.repo = repo

    def _alquiler_para_transicion(self, alquiler_id: int, usuario_id: int, nuevo: E) -> Alquiler:
        resultado = self.repo.para_transicion(alquiler_id)
        if resultado is None:
            raise NoEncontradoError("Alquiler no encontrado")
        alquiler, propietario_id = resultado
        responsable = alquiler.cliente_id if nuevo == E.CANCELADO else propietario_id
        if usuario_id != responsable:
            raise NoEsDuenioError("No podés realizar esta acción sobre el alquiler")
        if alquiler.estado not in ORIGENES[nuevo]:
            raise ReglaDeNegocioError(f"No se puede pasar de {alquiler.estado.value} a {nuevo.value}")
        return alquiler

    def devolver(self, alquiler_id: int, usuario_id: int) -> ResultadoRecargo:
        alquiler = self._alquiler_para_transicion(alquiler_id, usuario_id, E.FINALIZADO)
        hoy = fecha_de_hoy()
        importes = calcular_recargo(alquiler.fecha_fin, hoy, alquiler.precio_dia, alquiler.deposito)
        alquiler.fecha_devolucion = hoy
        alquiler.dias_atraso = importes.dias_atraso
        alquiler.recargo = importes.recargo
        alquiler.deposito_devuelto = importes.deposito_devuelto
        alquiler.deuda = importes.deuda
        self._guardar_transicion(alquiler, usuario_id, E.FINALIZADO)
        return importes

    def cambiar_estado(self, alquiler_id: int, usuario_id: int, nuevo: E) -> None:
        if nuevo == E.FINALIZADO:
            self.devolver(alquiler_id, usuario_id)
            return
        alquiler = self._alquiler_para_transicion(alquiler_id, usuario_id, nuevo)
        if nuevo == E.CONFIRMADO:
            rango = (alquiler.herramienta_id, alquiler.fecha_inicio, alquiler.fecha_fin)
            if self.repo.superpuestos(*rango, OCUPADOS):
                raise ConflictoError("Ya existe un alquiler que ocupa esas fechas")
            for otra in self.repo.superpuestos(*rango, (E.SOLICITADO,)):
                if otra.id != alquiler.id:
                    otra.estado = E.RECHAZADO
                    self.repo.registrar_estado(otra, E.SOLICITADO, usuario_id)
        self._guardar_transicion(alquiler, usuario_id, nuevo)

    def _guardar_transicion(self, alquiler: Alquiler, usuario_id: int, nuevo: E) -> None:
        anterior = alquiler.estado
        alquiler.estado = nuevo
        self.repo.registrar_estado(alquiler, anterior, usuario_id)
        self.repo.confirmar_cambios()
