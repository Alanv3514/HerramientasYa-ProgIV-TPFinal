from typing import Annotated

from fastapi import Depends
from sqlmodel import Session, select

from model.usuarios import Usuario
from repositories.database import get_session


class UsuarioRepository:
    def __init__(self, session: Annotated[Session, Depends(get_session)]):
        self.session = session

    def get_by_email(self, email: str) -> Usuario | None:
        return self.session.exec(select(Usuario).where(Usuario.email == email)).first()
