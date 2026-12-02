from datetime import date

from model.alquileres import Alquiler, EstadoAlquiler
from model.herramientas import EstadoHerramienta
from model.usuarios import EstadoUsuario
from repositories.alquileres import AlquilerRepository
from services.errores import ConflictoError, NoEncontradoError, NoEsDuenioError, ReglaDeNegocioError
from services.reglas_alquileres import calcular_costo, validar_fechas

OCUPADOS = (EstadoAlquiler.CONFIRMADO, EstadoAlquiler.EN_CURSO)


def solicitar(repo: AlquilerRepository, herramienta_id: int, inicio: date, fin: date, cliente_id: int):
    herramienta = repo.herramienta_para_operar(herramienta_id)
    if herramienta is None:
        raise NoEncontradoError("Herramienta no encontrada")
    if herramienta.propietario_id == cliente_id:
        raise ReglaDeNegocioError("No podés alquilar tu propia herramienta")
    if (
        herramienta.oculta
        or herramienta.estado != EstadoHerramienta.ACTIVA
        or herramienta.propietario.estado != EstadoUsuario.VALIDADO
    ):
        raise ReglaDeNegocioError("La herramienta no está disponible para alquilar")
    validar_fechas(inicio, fin, date.today())
    if repo.superpuestos(herramienta_id, inicio, fin, OCUPADOS):
        raise ConflictoError("La herramienta ya está reservada para esas fechas")
    dias, costo = calcular_costo(inicio, fin, herramienta.precio_dia)
    return repo.crear(
        Alquiler(
            herramienta_id=herramienta_id,
            cliente_id=cliente_id,
            fecha_inicio=inicio,
            fecha_fin=fin,
            dias=dias,
            costo=costo,
            precio_dia=herramienta.precio_dia,
            deposito=herramienta.deposito,
        )
    )


def detalle(repo: AlquilerRepository, alquiler_id: int, usuario_id: int):
    alquiler = repo.obtener(alquiler_id)
    if alquiler is None:
        raise NoEncontradoError("Alquiler no encontrado")
    if usuario_id not in (alquiler.cliente_id, repo.propietario_id(alquiler.herramienta_id)):
        raise NoEsDuenioError("Solo las partes pueden ver el alquiler")
    return alquiler
