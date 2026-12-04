from abc import ABC, abstractmethod

from dependencies import AdministracionRepositoryDep, AlquilerRepositoryDep
from model.alquileres import EstadoAlquiler
from model.usuarios import EstadoUsuario
from services.errores import NoEncontradoError, ReglaDeNegocioError


class AdministracionServiceInterface(ABC):
    @abstractmethod
    def listar(self, estado, offset, limit): ...

    @abstractmethod
    def cambiar_estado(self, usuario_id, nuevo, motivo, admin_id): ...


class AdministracionService(AdministracionServiceInterface):
    def __init__(self, repo: AdministracionRepositoryDep, alquileres: AlquilerRepositoryDep):
        self.repo = repo
        self.alquileres = alquileres

    def listar(self, estado, offset, limit):
        return self.repo.listar(estado, offset, limit)

    def cambiar_estado(self, usuario_id, nuevo, motivo, admin_id):
        usuario = self.repo.para_editar(usuario_id)
        if usuario is None:
            raise NoEncontradoError("Usuario no encontrado")
        anterior = usuario.estado
        if nuevo == EstadoUsuario.PENDIENTE or anterior == nuevo:
            raise ReglaDeNegocioError("Cambio de estado inválido")
        if usuario.id == admin_id and nuevo == EstadoUsuario.SUSPENDIDO:
            raise ReglaDeNegocioError("No podés suspender tu propia cuenta")
        if EstadoUsuario.SUSPENDIDO in (anterior, nuevo) and not motivo:
            raise ReglaDeNegocioError("Indicá el motivo de la suspensión o reactivación")
        if nuevo == EstadoUsuario.SUSPENDIDO:
            for solicitud in self.repo.solicitudes_pendientes(usuario_id):
                solicitud.estado = EstadoAlquiler.RECHAZADO
                self.alquileres.registrar_estado(solicitud, EstadoAlquiler.SOLICITADO, admin_id)
        usuario.estado = nuevo
        self.repo.guardar(usuario, anterior, admin_id, motivo)
