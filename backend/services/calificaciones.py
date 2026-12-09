from abc import ABC, abstractmethod
from collections.abc import Collection, Sequence
from dataclasses import dataclass

from dependencies import AlquilerRepositoryDep, CalificacionRepositoryDep
from model import permisos as P
from model.alquileres import Alquiler, EstadoAlquiler
from model.calificaciones import Calificacion, CalificacionBase
from model.usuarios import Usuario
from services.errores import ConflictoError, NoEncontradoError, NoEsDuenioError, ReglaDeNegocioError

ULTIMAS_RESENAS = 5  # RF-21


@dataclass(frozen=True)
class Reputacion:
    usuario: Usuario  # #36: la página pública dice de quién es
    promedios: dict[str, tuple[float, int]]  # rol → (promedio, cantidad)
    resenas: Sequence[tuple[Calificacion, str]]  # cada una con el nombre de su autor


def a_quien_califica(alquiler: Alquiler, propietario_id: int, autor_id: int) -> tuple[int, str]:
    """RF-20 y RN-09: cada parte califica a la otra, y solo con el alquiler finalizado."""
    if autor_id not in (alquiler.cliente_id, propietario_id):
        raise NoEsDuenioError("Solo las partes del alquiler pueden calificar")
    if alquiler.estado != EstadoAlquiler.FINALIZADO:
        raise ReglaDeNegocioError("Solo se puede calificar un alquiler finalizado")
    if autor_id == alquiler.cliente_id:
        return propietario_id, P.PROPIETARIO
    return alquiler.cliente_id, P.CLIENTE


class CalificacionServiceInterface(ABC):
    @abstractmethod
    def calificar(self, alquiler_id: int, autor_id: int, base: CalificacionBase) -> Calificacion: ...

    @abstractmethod
    def reputacion(self, usuario_id: int) -> Reputacion: ...

    @abstractmethod
    def promedios_de(self, usuario_ids: Collection[int], rol: str) -> dict[int, tuple[float, int]]: ...


class CalificacionService(CalificacionServiceInterface):
    def __init__(self, repo: CalificacionRepositoryDep, alquileres: AlquilerRepositoryDep):
        self.repo = repo
        self.alquileres = alquileres

    def calificar(self, alquiler_id: int, autor_id: int, base: CalificacionBase) -> Calificacion:
        alquiler = self.alquileres.obtener(alquiler_id)
        if alquiler is None:
            raise NoEncontradoError("Alquiler no encontrado")
        propietario_id = self.alquileres.propietario_id(alquiler.herramienta_id)
        calificado_id, rol = a_quien_califica(alquiler, propietario_id, autor_id)
        creada = self.repo.create_calificacion(
            Calificacion(
                puntaje=base.puntaje,
                comentario=base.comentario,
                alquiler_id=alquiler_id,
                autor_id=autor_id,
                calificado_id=calificado_id,
                rol_calificado=rol,
            )
        )
        if creada is None:
            raise ConflictoError("Ya calificaste este alquiler")
        return creada

    def reputacion(self, usuario_id: int) -> Reputacion:
        usuario = self.repo.get_usuario(usuario_id)
        if usuario is None:
            raise NoEncontradoError("Usuario no encontrado")
        return Reputacion(usuario, self.repo.promedios(usuario_id), self.repo.ultimas(usuario_id, ULTIMAS_RESENAS))

    def promedios_de(self, usuario_ids: Collection[int], rol: str) -> dict[int, tuple[float, int]]:
        # Los que no tienen calificaciones en ese rol no aparecen en el resultado.
        return self.repo.promedios_de(usuario_ids, rol)
