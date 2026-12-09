from typing import Annotated

from fastapi import Depends
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from model.roles import Role, UsuarioRol
from model.usuarios import Usuario
from repositories.database import get_session


class UsuarioRepository:
    def __init__(self, session: Annotated[Session, Depends(get_session)]):
        self.session = session

    def get_by_id(self, usuario_id: int) -> Usuario | None:
        return self.session.get(Usuario, usuario_id)

    def get_by_email(self, email: str) -> Usuario | None:
        return self.session.exec(select(Usuario).where(Usuario.email == email)).first()

    def actualizar(self, usuario: Usuario, cambios: dict) -> None:
        usuario.sqlmodel_update(cambios)
        self.session.add(usuario)
        self.session.commit()

    def agregar_rol(self, usuario: Usuario, nombre: str) -> None:
        rol = self.session.exec(select(Role).where(Role.name == nombre)).one()
        clave = (usuario.id, rol.id)
        if self.session.get(UsuarioRol, clave):
            return
        self.session.add(UsuarioRol(usuario_id=usuario.id, rol_id=rol.id))
        try:
            self.session.commit()
        except IntegrityError:
            self.session.rollback()
            # Dos pedidos simultáneos pueden sumar el mismo rol.
            if self.session.get(UsuarioRol, clave) is None:
                raise
