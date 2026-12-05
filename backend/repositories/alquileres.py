from collections.abc import Sequence
from datetime import date

from sqlalchemy import func, update
from sqlmodel import col, select

from dependencies import SessionDep
from model.alquileres import OCUPADOS, Alquiler, EstadoAlquiler, HistorialEstadoAlquiler
from model.calificaciones import Calificacion
from model.herramientas import Herramienta
from model.usuarios import Usuario


class AlquilerRepository:
    def __init__(self, session: SessionDep):
        self.session = session

    def herramienta_para_operar(self, herramienta_id: int):
        # Todas las escrituras de alquileres de la misma herramienta se ordenan en PostgreSQL.
        if self.session.get_bind().dialect.name == "sqlite":
            # SQLite ignora FOR UPDATE. Una escritura sin cambio reserva el turno de escritura.
            self.session.execute(
                update(Herramienta).where(Herramienta.id == herramienta_id).values(estado=Herramienta.estado)
            )
        consulta = select(Herramienta).where(Herramienta.id == herramienta_id).with_for_update()
        return self.session.exec(consulta).first()

    def obtener(self, alquiler_id: int):
        return self.session.get(Alquiler, alquiler_id)

    def superpuestos(self, herramienta_id: int, inicio: date, fin: date, estados: tuple[EstadoAlquiler, ...]):
        consulta = select(Alquiler).where(
            Alquiler.herramienta_id == herramienta_id,
            Alquiler.fecha_inicio <= fin,
            Alquiler.fecha_fin >= inicio,
            col(Alquiler.estado).in_(estados),
        )
        return self.session.exec(consulta).all()

    def registrar_estado(self, alquiler: Alquiler, anterior: EstadoAlquiler | None, usuario_id: int):
        self.session.add(
            HistorialEstadoAlquiler(
                alquiler_id=alquiler.id, usuario_id=usuario_id, estado_anterior=anterior, estado_nuevo=alquiler.estado
            )
        )

    def crear(self, alquiler: Alquiler):
        self.session.add(alquiler)
        self.session.flush()
        self.registrar_estado(alquiler, None, alquiler.cliente_id)
        self.session.commit()
        self.session.refresh(alquiler)
        return alquiler

    def propietario_id(self, herramienta_id: int):
        return self.session.exec(select(Herramienta.propietario_id).where(Herramienta.id == herramienta_id)).one()

    def tiene_activos(self, herramienta_id: int) -> bool:
        # RN-11: bloquea pausar o sacar de servicio una herramienta con alquileres en curso.
        consulta = (
            select(Alquiler.id)
            .where(Alquiler.herramienta_id == herramienta_id, col(Alquiler.estado).in_(OCUPADOS))
            .limit(1)
        )
        return self.session.exec(consulta).first() is not None

    def ocupados_desde(self, herramienta_id: int, desde: date) -> Sequence[Alquiler]:
        # RF-14: fechas ocupadas desde hoy; el rango original del alquiler.
        consulta = (
            select(Alquiler)
            .where(
                Alquiler.herramienta_id == herramienta_id,
                col(Alquiler.estado).in_(OCUPADOS),
                Alquiler.fecha_fin >= desde,
            )
            .order_by(Alquiler.fecha_inicio, Alquiler.id)
        )
        return self.session.exec(consulta).all()

    def pendientes_por_herramienta(self, propietario_id: int) -> dict[int, int]:
        # RF-11: solicitudes pendientes por herramienta del dueño, en una sola consulta.
        consulta = (
            select(Alquiler.herramienta_id, func.count())
            .join(Herramienta, Herramienta.id == Alquiler.herramienta_id)
            .where(
                Herramienta.propietario_id == propietario_id,
                Alquiler.estado == EstadoAlquiler.SOLICITADO,
            )
            .group_by(Alquiler.herramienta_id)
        )
        return {herramienta_id: cantidad for herramienta_id, cantidad in self.session.exec(consulta).all()}

    def listar_propios(self, usuario_id, como, estado, offset, limit):
        propietario = como == "propietario"
        parte = Alquiler.cliente_id if propietario else Herramienta.propietario_id
        titular = Herramienta.propietario_id if propietario else Alquiler.cliente_id
        # RN-09: si quien mira ya calificó. Va en la misma consulta, no una por fila (RNF-09).
        calificado = (
            select(Calificacion.id)
            .where(Calificacion.alquiler_id == Alquiler.id, Calificacion.autor_id == usuario_id)
            .exists()
        )
        consulta = (
            select(Alquiler, Herramienta.nombre, Usuario.id, Usuario.nombre, calificado)
            .join(Herramienta, Herramienta.id == Alquiler.herramienta_id)
            .join(Usuario, Usuario.id == parte)
            .where(titular == usuario_id)
        )
        if estado is not None:
            consulta = consulta.where(Alquiler.estado == estado)
        return self.session.exec(consulta.order_by(Alquiler.id.desc()).offset(offset).limit(limit)).all()
