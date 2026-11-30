from sqlalchemy import column, table
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, col, select

from model.roles import Role
from model.usuarios import Usuario
from services.errores import ConflictoError


class RegistroRepository:
    def __init__(self, session: Session):
        self.session = session

    def existe_carrera(self, carrera_id: int) -> bool:
        # La #10 crea esta tabla. Solo consultamos el id definido en el contrato.
        carrera = table("carrera", column("id"))
        return self.session.exec(select(carrera.c.id).where(carrera.c.id == carrera_id)).first() is not None

    def roles_por_nombre(self, nombres: set[str]) -> list[Role]:
        return list(self.session.exec(select(Role).where(col(Role.name).in_(nombres))).all())

    def guardar(self, usuario: Usuario) -> int:
        self.session.add(usuario)
        try:
            self.session.commit()
        except IntegrityError:
            self.session.rollback()
            if self.session.exec(select(Usuario.id).where(Usuario.email == usuario.email)).first() is not None:
                raise ConflictoError("El email ya está registrado") from None
            raise
        self.session.refresh(usuario)
        return usuario.id
