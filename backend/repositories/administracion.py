from sqlalchemy import update
from sqlmodel import select

from dependencies import SessionDep
from model.alquileres import Alquiler, EstadoAlquiler
from model.carreras import Carrera
from model.herramientas import Herramienta
from model.usuarios import CambioEstadoUsuario, Usuario


class AdministracionRepository:
    def __init__(self, session: SessionDep):
        self.session = session

    def listar(self, estado, offset, limit):
        consulta = select(Usuario, Carrera).join(Carrera, Carrera.id == Usuario.carrera_id)
        if estado is not None:
            consulta = consulta.where(Usuario.estado == estado)
        return self.session.exec(consulta.order_by(Usuario.id).offset(offset).limit(limit)).all()

    def para_editar(self, usuario_id):
        if self.session.get_bind().dialect.name == "sqlite":
            self.session.execute(update(Usuario).where(Usuario.id == usuario_id).values(estado=Usuario.estado))
        return self.session.exec(
            select(Usuario).where(Usuario.id == usuario_id).with_for_update().execution_options(populate_existing=True)
        ).first()

    def solicitudes_pendientes(self, propietario_id):
        # Mismo orden de bloqueo que las transiciones: primero la herramienta y luego el alquiler.
        herramientas = select(Herramienta.id).where(Herramienta.propietario_id == propietario_id)
        self.session.exec(herramientas.order_by(Herramienta.id).with_for_update()).all()
        return self.session.exec(
            select(Alquiler).where(
                Alquiler.herramienta_id.in_(herramientas), Alquiler.estado == EstadoAlquiler.SOLICITADO
            )
        ).all()

    def guardar(self, usuario, anterior, admin_id, motivo):
        self.session.add(
            CambioEstadoUsuario(
                usuario_id=usuario.id,
                admin_id=admin_id,
                estado_anterior=anterior,
                estado_nuevo=usuario.estado,
                motivo=motivo,
            )
        )
        self.session.commit()
