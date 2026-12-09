from sqlmodel import func, select

from dependencies import SessionDep
from model.herramientas import FotoHerramienta


class FotoRepository:
    def __init__(self, session: SessionDep):
        self.session = session

    def contar(self, herramienta_id: int) -> int:
        statement = select(func.count()).where(FotoHerramienta.herramienta_id == herramienta_id)
        return self.session.exec(statement).one()

    def siguiente_orden(self, herramienta_id: int) -> int:
        statement = select(func.coalesce(func.max(FotoHerramienta.orden), 0)).where(
            FotoHerramienta.herramienta_id == herramienta_id
        )
        return self.session.exec(statement).one() + 1

    def get_by_id(self, foto_id: int) -> FotoHerramienta | None:
        return self.session.get(FotoHerramienta, foto_id)

    def get_by_archivo(self, archivo: str) -> FotoHerramienta | None:
        return self.session.exec(select(FotoHerramienta).where(FotoHerramienta.archivo == archivo)).first()

    def create_foto(self, foto: FotoHerramienta) -> FotoHerramienta:
        self.session.add(foto)
        self.session.commit()
        self.session.refresh(foto)
        return foto

    def delete_foto(self, foto: FotoHerramienta) -> None:
        self.session.delete(foto)
        self.session.commit()
