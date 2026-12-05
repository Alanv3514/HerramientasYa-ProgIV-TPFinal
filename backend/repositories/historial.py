from collections.abc import Sequence
from decimal import Decimal

from sqlmodel import col, func, select

from dependencies import SessionDep
from model.alquileres import Alquiler, EstadoAlquiler
from model.herramientas import Herramienta
from model.usuarios import Usuario

# De quién es el historial (RF-22): la columna que se compara con el id pedido.
TITULAR = {
    "propietario": Herramienta.propietario_id,
    "cliente": Alquiler.cliente_id,
    "herramienta": Alquiler.herramienta_id,
}


class HistorialRepository:
    def __init__(self, session: SessionDep):
        self.session = session

    def totales(self, por: str, titular_id: int) -> tuple[Decimal, int]:
        # Costo más recargo por atraso, sumado por la base (RNF-08). El depósito no cuenta: es una garantía.
        monto = Alquiler.costo + func.coalesce(Alquiler.recargo, 0)
        consulta = (
            select(func.coalesce(func.sum(monto), 0), func.count())
            .select_from(Alquiler)
            .join(Herramienta, Herramienta.id == Alquiler.herramienta_id)
            .where(Alquiler.estado == EstadoAlquiler.FINALIZADO, TITULAR[por] == titular_id)
        )
        return self.session.exec(consulta).one()

    def fetch_finalizados(
        self, por: str, titular_id: int, offset: int, limit: int
    ) -> Sequence[tuple[Alquiler, str, int, str]]:
        # La otra parte: el cliente ve al propietario; el propietario (o su herramienta), al cliente.
        otra_parte = Herramienta.propietario_id if por == "cliente" else Alquiler.cliente_id
        consulta = (
            select(Alquiler, Herramienta.nombre, Usuario.id, Usuario.nombre)
            .join(Herramienta, Herramienta.id == Alquiler.herramienta_id)
            .join(Usuario, Usuario.id == otra_parte)
            .where(Alquiler.estado == EstadoAlquiler.FINALIZADO, TITULAR[por] == titular_id)
            .order_by(col(Alquiler.fecha_devolucion).desc(), col(Alquiler.id).desc())
            .offset(offset)
            .limit(limit)
        )
        return self.session.exec(consulta).all()
