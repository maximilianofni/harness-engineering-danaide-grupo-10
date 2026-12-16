"""MDA-6 T5 — Revisor periódico.

R8. El sistema revisa los tickets vencidos cada 5 minutos por defecto; la frecuencia se configura.
D5 (MDA-6): tarea de fondo que revisa al arrancar y después cada intervalo, y termina con la aplicación.
D6 (MDA-6): un error en una revisión queda en el log y no detiene al revisor.

Los tests usan intervalos de milisegundos para no esperar 5 minutos.
"""

import logging
import time
from datetime import timedelta

from fastapi.testclient import TestClient

from mesa_de_ayuda.revisor import RevisorDeVencimientos

INTERVALO_CORTO = timedelta(milliseconds=10)


def _esperar(condicion, segundos: float = 3.0) -> bool:
    limite = time.monotonic() + segundos
    while time.monotonic() < limite:
        if condicion():
            return True
        time.sleep(0.01)
    return condicion()


class _ServicioDePrueba:
    def __init__(self, fallas: int = 0) -> None:
        self.revisiones = 0
        self.fallas = fallas

    def revisar(self) -> int:
        self.revisiones += 1
        if self.revisiones <= self.fallas:
            raise RuntimeError("Base no disponible")
        return 0


def test_r8_revisor_revisa_al_arrancar_y_cada_intervalo():
    servicio = _ServicioDePrueba()
    revisor = RevisorDeVencimientos(servicio.revisar, timedelta(hours=1))

    revisor.iniciar()
    try:
        # Con un intervalo de una hora, solo puede ser la revisión del arranque.
        assert _esperar(lambda: servicio.revisiones == 1)
    finally:
        revisor.detener()

    servicio = _ServicioDePrueba()
    revisor = RevisorDeVencimientos(servicio.revisar, INTERVALO_CORTO)
    revisor.iniciar()
    try:
        assert _esperar(lambda: servicio.revisiones >= 3)
    finally:
        revisor.detener()


def test_r8_revisor_sigue_despues_de_un_error(caplog):
    servicio = _ServicioDePrueba(fallas=2)
    revisor = RevisorDeVencimientos(servicio.revisar, INTERVALO_CORTO)

    with caplog.at_level(logging.ERROR, logger="mesa_de_ayuda.revisor"):
        revisor.iniciar()
        try:
            assert _esperar(lambda: servicio.revisiones >= 4)
        finally:
            revisor.detener()

    assert "Falló la revisión de tickets vencidos" in caplog.text


def test_r8_revisor_se_detiene_al_cerrar():
    servicio = _ServicioDePrueba()
    revisor = RevisorDeVencimientos(servicio.revisar, INTERVALO_CORTO)
    revisor.iniciar()
    assert _esperar(lambda: servicio.revisiones >= 1)

    revisor.detener()
    revisiones = servicio.revisiones
    time.sleep(0.1)

    assert not revisor.activo
    assert servicio.revisiones == revisiones


def test_r8_la_aplicacion_escala_un_vencido_al_arrancar(cliente, reloj, reloj_sesiones, reloj_vencimientos):
    from mesa_de_ayuda.app import create_app

    ticket_id = cliente.post("/tickets", json={"prioridad": "critica", "titulo": "Sin acceso"}).json()["id"]
    reloj_vencimientos.avanzar(hours=5)
    app = create_app(
        reloj=reloj,
        reloj_sesiones=reloj_sesiones,
        reloj_vencimientos=reloj_vencimientos,
        intervalo_revision=timedelta(hours=1),
    )

    # Entrar al `with` arranca la aplicación, y con ella el revisor.
    with TestClient(app):
        assert _esperar(lambda: app.state.ticket_service.get(ticket_id).nivel == 2)

    assert not app.state.revisor.activo


def test_r8_la_aplicacion_toma_el_intervalo_de_la_configuracion(monkeypatch):
    from mesa_de_ayuda.app import create_app

    monkeypatch.setenv("MESA_DE_AYUDA_MINUTOS_REVISION_SLA", "7")

    assert create_app().state.revisor.intervalo == timedelta(minutes=7)
