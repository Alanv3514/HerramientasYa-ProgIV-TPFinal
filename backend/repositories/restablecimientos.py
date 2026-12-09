from datetime import datetime

from sqlmodel import col, select, update

from dependencies import SessionDep
from model.restablecimientos import TokenRestablecimiento
from model.usuarios import Usuario


class RestablecimientoRepository:
    def __init__(self, session: SessionDep):
        self.session = session

    def crear(self, token: TokenRestablecimiento) -> None:
        self.session.add(token)
        self.session.commit()

    def get_by_hash(self, token_hash: str) -> TokenRestablecimiento | None:
        consulta = select(TokenRestablecimiento).where(TokenRestablecimiento.token_hash == token_hash)
        return self.session.exec(consulta).first()

    def usar(self, token_id: int, usuario: Usuario, password_hash: str, ahora: datetime) -> bool:
        """Marca el token como usado y guarda la contraseña nueva, en una sola transacción.

        El UPDATE con `usado_en IS NULL` hace que, si llegan dos pedidos con el mismo link a la vez,
        solo uno lo marque: el otro ve 0 filas y no cambia nada.
        """
        pendientes = col(TokenRestablecimiento.usado_en).is_(None)
        marcado = self.session.execute(
            update(TokenRestablecimiento)
            .where(TokenRestablecimiento.id == token_id, pendientes)
            .values(usado_en=ahora)
        )
        if marcado.rowcount != 1:
            self.session.rollback()
            return False
        # Los otros links que haya pedido el usuario dejan de servir.
        self.session.execute(
            update(TokenRestablecimiento)
            .where(TokenRestablecimiento.usuario_id == usuario.id, pendientes)
            .values(usado_en=ahora)
        )
        usuario.password_hash = password_hash
        self.session.add(usuario)
        self.session.commit()
        return True
