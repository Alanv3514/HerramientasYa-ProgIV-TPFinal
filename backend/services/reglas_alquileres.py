from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from services.errores import ReglaDeNegocioError


def validar_fechas(inicio: date, fin: date, hoy: date) -> None:
    # RN-03: quien llama proporciona hoy para que la regla sea pura.
    if inicio < hoy:
        raise ReglaDeNegocioError("La fecha de inicio no puede ser anterior a hoy")
    if fin < inicio:
        raise ReglaDeNegocioError("El fin no puede ser anterior al inicio")
    if (fin - inicio).days + 1 > 30:
        raise ReglaDeNegocioError("El alquiler no puede superar los 30 días")


def se_superponen(a: tuple[date, date], b: tuple[date, date]) -> bool:
    return a[0] <= b[1] and b[0] <= a[1]


def calcular_costo(inicio: date, fin: date, precio_dia: Decimal) -> tuple[int, Decimal]:
    dias = (fin - inicio).days + 1
    return dias, precio_dia * dias


@dataclass(frozen=True)
class ResultadoRecargo:
    dias_atraso: int
    recargo: Decimal
    deposito_devuelto: Decimal
    deuda: Decimal


def calcular_recargo(fecha_fin: date, devolucion: date, precio_dia: Decimal, deposito: Decimal) -> ResultadoRecargo:
    dias = max(0, (devolucion - fecha_fin).days)
    recargo = precio_dia * dias
    saldo = deposito - recargo
    cero = Decimal("0.00")
    return ResultadoRecargo(dias, recargo, max(cero, saldo), max(cero, -saldo))
