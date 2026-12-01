from collections.abc import Sequence

from sqlmodel import func, select

from dependencies import SessionDep
from model.carreras import Carrera
from model.herramientas import EstadoHerramienta, Herramienta, HerramientaBase, HerramientaCarrera


class HerramientaRepository:
    def __init__(self, session: SessionDep):
        self.session = session

    def get_by_id(self, herramienta_id: int) -> Herramienta | None:
        return self.session.get(Herramienta, herramienta_id)

    def create_herramienta(
        self, base: HerramientaBase, propietario_id: int, carreras: Sequence[Carrera]
    ) -> Herramienta:
        herramienta = Herramienta(**base.model_dump(), propietario_id=propietario_id, carreras=list(carreras))
        self.session.add(herramienta)
        self.session.commit()
        self.session.refresh(herramienta)
        return herramienta

    def update_herramienta(
        self,
        herramienta: Herramienta,
        base: HerramientaBase,
        carreras: Sequence[Carrera],
        estado: EstadoHerramienta | None = None,
    ) -> Herramienta:
        for campo, valor in base.model_dump().items():
            setattr(herramienta, campo, valor)
        herramienta.carreras = list(carreras)
        if estado is not None:
            herramienta.estado = estado
        self.session.add(herramienta)
        self.session.commit()
        self.session.refresh(herramienta)
        return herramienta

    def contar_por_categoria(self, categoria_id: int) -> int:
        statement = select(func.count()).select_from(Herramienta).where(Herramienta.categoria_id == categoria_id)
        return self.session.exec(statement).one()

    def contar_por_carrera(self, carrera_id: int) -> int:
        # El conteo lo hace la base, no Python (RNF-08).
        statement = (
            select(func.count())
            .select_from(HerramientaCarrera)
            .where(HerramientaCarrera.carrera_id == carrera_id)
        )
        return self.session.exec(statement).one()
