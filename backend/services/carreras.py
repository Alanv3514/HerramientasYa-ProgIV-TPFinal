from abc import ABC, abstractmethod
from collections.abc import Sequence

from dependencies import CarreraRepositoryDep
from model.carreras import Carrera, CarreraBase
from services.errores import ConflictoError


class CarreraServiceInterface(ABC):
    @abstractmethod
    def get_carreras(self, offset: int, limit: int) -> Sequence[Carrera]: ...

    @abstractmethod
    def get_carrera_by_id(self, carrera_id: int) -> Carrera | None: ...

    @abstractmethod
    def create_carrera(self, base: CarreraBase) -> Carrera: ...

    @abstractmethod
    def update_carrera(self, carrera: Carrera, base: CarreraBase) -> Carrera: ...

    @abstractmethod
    def delete_carrera(self, carrera: Carrera) -> None: ...


class CarreraService(CarreraServiceInterface):
    def __init__(self, repo: CarreraRepositoryDep):
        self.repo = repo

    def get_carreras(self, offset: int = 0, limit: int = 20) -> Sequence[Carrera]:
        return self.repo.fetch_carreras(offset, limit)

    def get_carrera_by_id(self, carrera_id: int) -> Carrera | None:
        return self.repo.get_by_id(carrera_id)

    def create_carrera(self, base: CarreraBase) -> Carrera:
        if self.repo.get_by_nombre(base.nombre):
            raise ConflictoError("Ya existe una carrera con ese nombre")
        return self.repo.create_carrera(base)

    def update_carrera(self, carrera: Carrera, base: CarreraBase) -> Carrera:
        otra = self.repo.get_by_nombre(base.nombre)
        if otra and otra.id != carrera.id:
            raise ConflictoError("Ya existe una carrera con ese nombre")
        return self.repo.update_carrera(carrera, base)

    def delete_carrera(self, carrera: Carrera) -> None:
        # RF-24: no se borra una carrera con usuarios ni con herramientas.
        if self.repo.contar_usuarios(carrera.id) > 0:
            raise ConflictoError("La carrera tiene usuarios asociados")
        if self.repo.contar_herramientas(carrera.id) > 0:
            raise ConflictoError("La carrera tiene herramientas asociadas")
        self.repo.delete_carrera(carrera)
