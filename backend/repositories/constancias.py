from datetime import datetime

from sqlmodel import col, select

from dependencies import SessionDep
from model.constancias import Constancia


class ConstanciaRepository:
    def __init__(self, session: SessionDep):
        self.session = session

    def get_by_usuario(self, usuario_id: int) -> Constancia | None:
        return self.session.exec(select(Constancia).where(Constancia.usuario_id == usuario_id)).first()

    def resumen_de(self, usuario_ids: list[int]) -> dict[int, tuple[datetime, str | None]]:
        """Fecha y motivo de rechazo de varios usuarios en una consulta, sin traer los archivos."""
        if not usuario_ids:
            return {}
        filas = self.session.exec(
            select(Constancia.usuario_id, Constancia.subida_en, Constancia.motivo_rechazo).where(
                col(Constancia.usuario_id).in_(usuario_ids)
            )
        ).all()
        return {usuario_id: (subida_en, motivo) for usuario_id, subida_en, motivo in filas}

    def guardar(self, constancia: Constancia) -> Constancia:
        self.session.add(constancia)
        self.session.commit()
        self.session.refresh(constancia)
        return constancia
