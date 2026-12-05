from abc import ABC, abstractmethod
from datetime import date

from dependencies import AlquilerRepositoryDep
from model.alquileres import OCUPADOS, Alquiler
from model.herramientas import EstadoHerramienta
from model.usuarios import EstadoUsuario
from services.errores import ConflictoError, NoEncontradoError, NoEsDuenioError, ReglaDeNegocioError
from services.reglas_alquileres import calcular_costo, validar_fechas
from utils.fechas import fecha_de_hoy


class AlquilerServiceInterface(ABC):
    @abstractmethod
    def listar_propios(self, usuario_id, como, estado, offset, limit): ...

    @abstractmethod
    def solicitar(self, herramienta_id: int, inicio: date, fin: date, cliente_id: int) -> Alquiler: ...

    @abstractmethod
    def detalle(self, alquiler_id: int, usuario_id: int) -> Alquiler: ...


class AlquilerService(AlquilerServiceInterface):
    def __init__(self, repo: AlquilerRepositoryDep):
        self.repo = repo

    def solicitar(self, herramienta_id: int, inicio: date, fin: date, cliente_id: int) -> Alquiler:
        herramienta = self.repo.herramienta_para_operar(herramienta_id)
        if herramienta is None:
            raise NoEncontradoError("Herramienta no encontrada")
        if herramienta.propietario_id == cliente_id:
            raise ReglaDeNegocioError("No podés alquilar tu propia herramienta")
        if (
            herramienta.oculta
            or herramienta.estado != EstadoHerramienta.ACTIVA
            or herramienta.propietario.estado != EstadoUsuario.VALIDADO
        ):
            raise ReglaDeNegocioError("La herramienta no está disponible para alquilar")
        validar_fechas(inicio, fin, fecha_de_hoy())
        if self.repo.superpuestos(herramienta_id, inicio, fin, OCUPADOS):
            raise ConflictoError("La herramienta ya está reservada para esas fechas")
        dias, costo = calcular_costo(inicio, fin, herramienta.precio_dia)
        return self.repo.crear(
            Alquiler(
                herramienta_id=herramienta_id,
                cliente_id=cliente_id,
                fecha_inicio=inicio,
                fecha_fin=fin,
                dias=dias,
                costo=costo,
                precio_dia=herramienta.precio_dia,
                deposito=herramienta.deposito,
            )
        )

    def listar_propios(self, usuario_id, como, estado, offset, limit):
        return self.repo.listar_propios(usuario_id, como, estado, offset, limit)

    def detalle(self, alquiler_id: int, usuario_id: int) -> Alquiler:
        alquiler = self.repo.obtener(alquiler_id)
        if alquiler is None:
            raise NoEncontradoError("Alquiler no encontrado")
        if usuario_id not in (alquiler.cliente_id, self.repo.propietario_id(alquiler.herramienta_id)):
            raise NoEsDuenioError("Solo las partes pueden ver el alquiler")
        return alquiler
