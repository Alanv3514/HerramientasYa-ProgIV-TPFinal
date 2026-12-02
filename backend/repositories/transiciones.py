from sqlmodel import select

from model.alquileres import Alquiler
from repositories.alquileres import AlquilerRepository


class TransicionRepository(AlquilerRepository):
    def para_transicion(self, alquiler_id: int):
        herramienta_id = self.session.exec(select(Alquiler.herramienta_id).where(Alquiler.id == alquiler_id)).first()
        if herramienta_id is None:
            return None
        # Mismo bloqueo que al solicitar: recién después leemos estado y superposiciones.
        herramienta = self.herramienta_para_operar(herramienta_id)
        alquiler = self.session.get(Alquiler, alquiler_id, populate_existing=True)
        return alquiler, herramienta.propietario_id

    def confirmar_cambios(self):
        self.session.commit()
