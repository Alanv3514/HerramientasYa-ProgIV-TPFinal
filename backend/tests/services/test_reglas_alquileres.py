from datetime import date, timedelta
from decimal import Decimal

import pytest

from services.errores import ReglaDeNegocioError
from services.reglas_alquileres import calcular_costo, calcular_recargo, se_superponen, validar_fechas

HOY = date(2026, 12, 1)


def dia(n):
    return HOY + timedelta(days=n)


@pytest.mark.parametrize("inicio,fin", [(0, 0), (1, 30)])
def test_fechas_validas(inicio, fin):
    validar_fechas(dia(inicio), dia(fin), HOY)


@pytest.mark.parametrize("inicio,fin", [(-1, 0), (1, 0), (0, 30)])
def test_fechas_invalidas(inicio, fin):
    with pytest.raises(ReglaDeNegocioError):
        validar_fechas(dia(inicio), dia(fin), HOY)


@pytest.mark.parametrize(
    "a,b,esperado", [((0, 2), (2, 4), True), ((0, 2), (3, 4), False), ((0, 8), (2, 3), True), ((1, 1), (1, 1), True)]
)
def test_superposicion_simetrica(a, b, esperado):
    x, y = (dia(a[0]), dia(a[1])), (dia(b[0]), dia(b[1]))
    assert se_superponen(x, y) is esperado
    assert se_superponen(y, x) is esperado


@pytest.mark.parametrize("fin,total", [(0, "12.35"), (2, "37.05")])
def test_costo(fin, total):
    assert calcular_costo(HOY, dia(fin), Decimal("12.35")) == (fin + 1, Decimal(total))


@pytest.mark.parametrize(
    "dias,recargo,devuelto,deuda",
    [(-1, "0", "5", "0"), (0, "0", "5", "0"), (1, "2.50", "2.50", "0"), (2, "5", "0", "0"), (3, "7.50", "0", "2.50")],
)
def test_recargo(dias, recargo, devuelto, deuda):
    r = calcular_recargo(HOY, dia(dias), Decimal("2.50"), Decimal("5.00"))
    assert r.dias_atraso == max(0, dias)
    assert (r.recargo, r.deposito_devuelto, r.deuda) == tuple(map(Decimal, (recargo, devuelto, deuda)))
