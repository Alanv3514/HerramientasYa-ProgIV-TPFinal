from collections.abc import Sequence

from sqlmodel import func, select

from dependencies import SessionDep
from model.carreras import Carrera, CarreraBase
from model.herramientas import HerramientaCarrera
from model.usuarios import Usuario


class CarreraRepository:
    def __init__(self, session: SessionDep):
        self.session = session

    def fetch_carreras(self, offset: int = 0, limit: int = 20) -> Sequence[Carrera]:
        statement = select(Carrera).order_by(Carrera.nombre).offset(offset).limit(limit)
        return self.session.exec(statement).all()

    def get_by_id(self, carrera_id: int) -> Carrera | None:
        return self.session.get(Carrera, carrera_id)

    def get_by_nombre(self, nombre: str) -> Carrera | None:
        return self.session.exec(select(Carrera).where(Carrera.nombre == nombre)).first()

    def contar_usuarios(self, carrera_id: int) -> int:
        # El conteo lo hace la base, no Python (RNF-08).
        statement = select(func.count()).select_from(Usuario).where(Usuario.carrera_id == carrera_id)
        return self.session.exec(statement).one()

    def contar_herramientas(self, carrera_id: int) -> int:
        # RF-24: no se borra una carrera con herramientas asociadas.
        statement = (
            select(func.count())
            .select_from(HerramientaCarrera)
            .where(HerramientaCarrera.carrera_id == carrera_id)
        )
        return self.session.exec(statement).one()

    def create_carrera(self, base: CarreraBase) -> Carrera:
        carrera = Carrera(nombre=base.nombre)
        self.session.add(carrera)
        self.session.commit()
        self.session.refresh(carrera)
        return carrera

    def update_carrera(self, carrera: Carrera, base: CarreraBase) -> Carrera:
        carrera.nombre = base.nombre
        self.session.add(carrera)
        self.session.commit()
        self.session.refresh(carrera)
        return carrera

    def delete_carrera(self, carrera: Carrera) -> None:
        self.session.delete(carrera)
        self.session.commit()
