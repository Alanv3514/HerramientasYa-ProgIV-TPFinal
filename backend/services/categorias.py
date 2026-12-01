from abc import ABC, abstractmethod
from collections.abc import Sequence

from dependencies import CategoriaRepositoryDep
from model.categorias import Categoria, CategoriaBase
from services.errores import ConflictoError, ReglaDeNegocioError


class CategoriaServiceInterface(ABC):
    @abstractmethod
    def get_categorias(self, offset: int, limit: int) -> Sequence[Categoria]: ...

    @abstractmethod
    def get_categoria_by_id(self, categoria_id: int) -> Categoria | None: ...

    @abstractmethod
    def create_categoria(self, base: CategoriaBase) -> Categoria: ...

    @abstractmethod
    def update_categoria(self, categoria: Categoria, base: CategoriaBase) -> Categoria: ...

    @abstractmethod
    def delete_categoria(self, categoria: Categoria) -> None: ...


class CategoriaService(CategoriaServiceInterface):
    def __init__(self, repo: CategoriaRepositoryDep):
        self.repo = repo

    def get_categorias(self, offset: int = 0, limit: int = 20) -> Sequence[Categoria]:
        return self.repo.fetch_categorias(offset, limit)

    def get_categoria_by_id(self, categoria_id: int) -> Categoria | None:
        return self.repo.get_by_id(categoria_id)

    def create_categoria(self, base: CategoriaBase) -> Categoria:
        if self.repo.get_by_nombre(base.nombre):
            raise ConflictoError("Ya existe una categoría con ese nombre")
        return self.repo.create_categoria(base)

    def update_categoria(self, categoria: Categoria, base: CategoriaBase) -> Categoria:
        otra = self.repo.get_by_nombre(base.nombre)
        if otra and otra.id != categoria.id:
            raise ConflictoError("Ya existe una categoría con ese nombre")
        return self.repo.update_categoria(categoria, base)

    def delete_categoria(self, categoria: Categoria) -> None:
        # RF-06: no se borra una categoría con herramientas.
        if self.repo.contar_herramientas(categoria.id) > 0:
            raise ReglaDeNegocioError("La categoría tiene herramientas asociadas")
        self.repo.delete_categoria(categoria)
