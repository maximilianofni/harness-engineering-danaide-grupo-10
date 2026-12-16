"""Revisor de tickets vencidos (D5 y D6 de MDA-6).

Tarea de fondo que arranca y termina con la aplicación. Revisa al arrancar y
después cada intervalo. Un error en una revisión queda en el log y no lo detiene.
"""

import logging
import threading
from collections.abc import Callable
from datetime import timedelta

logger = logging.getLogger(__name__)


class RevisorDeVencimientos:
    def __init__(self, revisar: Callable[[], object], intervalo: timedelta) -> None:
        self._revisar = revisar
        self.intervalo = intervalo
        self._detenido = threading.Event()
        self._hilo: threading.Thread | None = None

    @property
    def activo(self) -> bool:
        return self._hilo is not None and self._hilo.is_alive()

    def iniciar(self) -> None:
        self._detenido.clear()
        self._hilo = threading.Thread(target=self._ciclo, name="revisor-de-vencimientos", daemon=True)
        self._hilo.start()

    def detener(self) -> None:
        self._detenido.set()
        if self._hilo is not None:
            self._hilo.join()

    def _ciclo(self) -> None:
        while not self._detenido.is_set():
            try:
                self._revisar()
            except Exception:
                # Un problema puntual no apaga el escalamiento automático (D6 de MDA-6).
                logger.exception("Falló la revisión de tickets vencidos; se reintenta en la próxima")
            # Espera el intervalo, o termina antes si se detiene la aplicación.
            self._detenido.wait(self.intervalo.total_seconds())
