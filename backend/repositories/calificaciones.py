from collections.abc import Collection, Sequence

from sqlalchemy.exc import IntegrityError
from sqlmodel import col, func, select

from dependencies import SessionDep
from model.calificaciones import Calificacion
from model.usuarios import Usuario


class CalificacionRepository:
    def __init__(self, session: SessionDep):
        self.session = session

    def create_calificacion(self, calificacion: Calificacion) -> Calificacion | None:
        self.session.add(calificacion)
        try:
            self.session.commit()
        except IntegrityError:
            # La restricción única: esa parte ya había calificado este alquiler.
            self.session.rollback()
            return None
        self.session.refresh(calificacion)
        return calificacion

    def existe_usuario(self, usuario_id: int) -> bool:
        return self.session.get(Usuario, usuario_id) is not None

    def promedios(self, usuario_id: int) -> dict[str, tuple[float, int]]:
        # El promedio y la cantidad los calcula la base, en una consulta para los dos roles (RNF-08).
        consulta = (
            select(Calificacion.rol_calificado, func.round(func.avg(Calificacion.puntaje), 1), func.count())
            .where(Calificacion.calificado_id == usuario_id)
            .group_by(Calificacion.rol_calificado)
        )
        return {rol: (promedio, cantidad) for rol, promedio, cantidad in self.session.exec(consulta).all()}

    def promedios_de(self, usuario_ids: Collection[int], rol: str) -> dict[int, tuple[float, int]]:
        # #37: la reputación de todos los usuarios de una página en una sola consulta, no una por fila (RNF-09).
        if not usuario_ids:
            return {}
        consulta = (
            select(Calificacion.calificado_id, func.round(func.avg(Calificacion.puntaje), 1), func.count())
            .where(col(Calificacion.calificado_id).in_(usuario_ids), Calificacion.rol_calificado == rol)
            .group_by(Calificacion.calificado_id)
        )
        return {usuario: (promedio, cantidad) for usuario, promedio, cantidad in self.session.exec(consulta).all()}

    def ultimas(self, usuario_id: int, cantidad: int) -> Sequence[tuple[Calificacion, str]]:
        # Con el nombre del autor en la misma consulta, para no pedirlo fila por fila (RNF-09).
        consulta = (
            select(Calificacion, Usuario.nombre)
            .join(Usuario, Usuario.id == Calificacion.autor_id)
            .where(Calificacion.calificado_id == usuario_id)
            .order_by(col(Calificacion.fecha).desc(), col(Calificacion.id).desc())
            .limit(cantidad)
        )
        return self.session.exec(consulta).all()
