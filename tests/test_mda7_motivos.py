"""MDA-7 T4 — Motivos de cierre.

R10. Cantidad de tickets cerrados con cada motivo.
D7 (MDA-7): primero los motivos de la configuración, en su orden, con 0 si no se usaron;
después, en orden alfabético, los que figuran en cierres pero ya no están en la configuración.

Motivos de los tests: resuelto, duplicado, fuera de alcance.
"""

from datetime import datetime, timezone


def _cerrar_nuevo(cliente, motivo: str) -> None:
    ticket_id = cliente.post("/tickets", json={"prioridad": "media", "titulo": "Sin acceso"}).json()["id"]
    cliente.post(f"/tickets/{ticket_id}/asignacion", json={"responsable": "ana"})
    cliente.post(f"/tickets/{ticket_id}/respuesta", json={"contenido": "Listo"})
    assert cliente.post(f"/tickets/{ticket_id}/cierre", json={"motivo": motivo}).status_code == 200


def _motivos(cliente, consulta: str = "") -> dict:
    respuesta = cliente.get(f"/reportes/motivos-cierre{consulta}")
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()["motivos"]


def test_r10_cuenta_cerrados_por_motivo(cliente):
    _cerrar_nuevo(cliente, "resuelto")
    _cerrar_nuevo(cliente, "resuelto")
    _cerrar_nuevo(cliente, "duplicado")
    # Un ticket abierto no cuenta.
    cliente.post("/tickets", json={"prioridad": "media", "titulo": "Abierto"})

    assert _motivos(cliente) == {"resuelto": 2, "duplicado": 1, "fuera de alcance": 0}


def test_r10_motivos_sin_usar_aparecen_con_0(cliente):
    motivos = _motivos(cliente)

    assert motivos == {"resuelto": 0, "duplicado": 0, "fuera de alcance": 0}
    assert list(motivos) == ["resuelto", "duplicado", "fuera de alcance"]


def test_r10_motivo_quitado_de_la_configuracion_sigue_apareciendo(
    cliente, monkeypatch, reloj, reloj_sesiones, reloj_vencimientos
):
    from conftest import con_sesion

    from mesa_de_ayuda.app import create_app

    _cerrar_nuevo(cliente, "fuera de alcance")
    _cerrar_nuevo(cliente, "duplicado")
    # La configuración cambia y quedan solo dos motivos.
    monkeypatch.setenv("MESA_DE_AYUDA_MOTIVOS_CIERRE", "resuelto,sin respuesta")
    reiniciado = con_sesion(
        create_app(reloj=reloj, reloj_sesiones=reloj_sesiones, reloj_vencimientos=reloj_vencimientos)
    )

    motivos = _motivos(reiniciado)

    assert list(motivos.items()) == [
        ("resuelto", 0),
        ("sin respuesta", 0),
        ("duplicado", 1),
        ("fuera de alcance", 1),
    ]


def test_r10_respeta_el_periodo(cliente, reloj):
    reloj.siguiente = datetime(2026, 12, 14, 10, 0, tzinfo=timezone.utc)
    _cerrar_nuevo(cliente, "duplicado")
    reloj.siguiente = datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc)
    _cerrar_nuevo(cliente, "resuelto")

    assert _motivos(cliente, "?desde=2026-12-15") == {"resuelto": 1, "duplicado": 0, "fuera de alcance": 0}
