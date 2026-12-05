from datetime import date, datetime, timedelta, timezone

# Argentina no cambia la hora desde 2009: alcanza con un desfase fijo, sin depender de la base de
# husos horarios del sistema (Windows no la trae).
ARGENTINA = timezone(timedelta(hours=-3))


def fecha_de_hoy() -> date:
    """El día de hoy en Argentina. El servidor corre en UTC: con date.today(), desde las 21 ya sería mañana."""
    return datetime.now(ARGENTINA).date()
