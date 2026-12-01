from collections.abc import Sequence

from sqlmodel import func, select

from dependencies import SessionDep
from model.categorias import Categoria, CategoriaBase
from model.herramientas import Herramienta


class CategoriaRepository:
    def __init__(self, session: SessionDep):
        self.session = session

    def fetch_categorias(self, offset: int = 0, limit: int = 20) -> Sequence[Categoria]:
        statement = select(Categoria).order_by(Categoria.nombre).offset(offset).limit(limit)
        return self.session.exec(statement).all()

    def get_by_id(self, categoria_id: int) -> Categoria | None:
        return self.session.get(Categoria, categoria_id)

    def get_by_nombre(self, nombre: str) -> Categoria | None:
        return self.session.exec(select(Categoria).where(Categoria.nombre == nombre)).first()

    def contar_herramientas(self, categoria_id: int) -> int:
        # El conteo lo hace la base, no Python (RNF-08).
        statement = select(func.count()).select_from(Herramienta).where(Herramienta.categoria_id == categoria_id)
        return self.session.exec(statement).one()

    def create_categoria(self, base: CategoriaBase) -> Categoria:
        categoria = Categoria(nombre=base.nombre, descripcion=base.descripcion)
        self.session.add(categoria)
        self.session.commit()
        self.session.refresh(categoria)
        return categoria

    def update_categoria(self, categoria: Categoria, base: CategoriaBase) -> Categoria:
        categoria.nombre = base.nombre
        categoria.descripcion = base.descripcion
        self.session.add(categoria)
        self.session.commit()
        self.session.refresh(categoria)
        return categoria

    def delete_categoria(self, categoria: Categoria) -> None:
        self.session.delete(categoria)
        self.session.commit()
