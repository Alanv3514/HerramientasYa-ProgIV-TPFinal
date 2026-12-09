from sqlalchemy.exc import IntegrityError
from sqlmodel import col, select

from dependencies import SessionDep
from model.carreras import Carrera
from model.constancias import Constancia
from model.roles import Role
from model.usuarios import Usuario


class RegistroRepository:
    def __init__(self, session: SessionDep):
        self.session = session

    def existe_carrera(self, carrera_id: int) -> bool:
        return self.session.get(Carrera, carrera_id) is not None

    def roles_por_nombre(self, nombres: set[str]) -> list[Role]:
        return list(self.session.exec(select(Role).where(col(Role.name).in_(nombres))).all())

    def create_usuario(self, usuario: Usuario, constancia: Constancia) -> Usuario | None:
        """None si el email ya existe. Lo detecta la base, así vale también con dos registros a la vez.
        El usuario y su constancia se guardan juntos: si algo falla, no queda ninguno (#130)."""
        self.session.add(usuario)
        try:
            self.session.flush()  # asigna el id del usuario; el email repetido falla acá
            constancia.usuario_id = usuario.id
            self.session.add(constancia)
            self.session.commit()
        except IntegrityError:
            self.session.rollback()
            if self.session.exec(select(Usuario.id).where(Usuario.email == usuario.email)).first() is not None:
                return None
            raise
        self.session.refresh(usuario)
        return usuario
