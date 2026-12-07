from collections import deque
from threading import Lock
from time import monotonic


class IntentosLogin:
    """Ventana móvil por IP para el proceso de la API (RNF-06)."""

    def __init__(self, reloj=monotonic):
        self.reloj = reloj
        self.fallos = {}
        self.lock = Lock()
        self.proxima_limpieza = 0.0

    def bloqueada(self, ip: str, registrar_fallo: bool = False) -> bool:
        with self.lock:
            ahora = self.reloj()
            limite = ahora - 900
            if ahora >= self.proxima_limpieza:
                self.fallos = {k: v for k, v in self.fallos.items() if v[-1] > limite}
                self.proxima_limpieza = ahora + 900
            fallos = self.fallos.get(ip, deque())
            while fallos and fallos[0] <= limite:
                fallos.popleft()
            if registrar_fallo and len(fallos) < 5:
                fallos.append(ahora)
                self.fallos[ip] = fallos
            return len(fallos) >= 5
