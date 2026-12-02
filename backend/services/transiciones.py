from model.alquileres import EstadoAlquiler as E
from repositories.transiciones import TransicionRepository
from services.alquileres import OCUPADOS
from services.errores import ConflictoError, NoEncontradoError, NoEsDuenioError, ReglaDeNegocioError

ORIGENES = {
    E.CONFIRMADO: (E.SOLICITADO,),
    E.RECHAZADO: (E.SOLICITADO,),
    E.EN_CURSO: (E.CONFIRMADO,),
    E.CANCELADO: (E.SOLICITADO, E.CONFIRMADO),
}


def cambiar_estado(repo: TransicionRepository, alquiler_id: int, usuario_id: int, nuevo: E):
    resultado = repo.para_transicion(alquiler_id)
    if resultado is None:
        raise NoEncontradoError("Alquiler no encontrado")
    alquiler, propietario_id = resultado
    responsable = alquiler.cliente_id if nuevo == E.CANCELADO else propietario_id
    if usuario_id != responsable:
        raise NoEsDuenioError("No podés realizar esta acción sobre el alquiler")
    if alquiler.estado not in ORIGENES[nuevo]:
        raise ReglaDeNegocioError(f"No se puede pasar de {alquiler.estado.value} a {nuevo.value}")
    if nuevo == E.CONFIRMADO:
        rango = (alquiler.herramienta_id, alquiler.fecha_inicio, alquiler.fecha_fin)
        if repo.superpuestos(*rango, OCUPADOS):
            raise ConflictoError("Ya existe un alquiler que ocupa esas fechas")
        for otra in repo.superpuestos(*rango, (E.SOLICITADO,)):
            if otra.id != alquiler.id:
                otra.estado = E.RECHAZADO
                repo.registrar_estado(otra, E.SOLICITADO, usuario_id)
    anterior = alquiler.estado
    alquiler.estado = nuevo
    repo.registrar_estado(alquiler, anterior, usuario_id)
    repo.confirmar_cambios()
