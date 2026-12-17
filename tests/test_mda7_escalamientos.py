"""MDA-7 T5 — Escalamientos.

R11. Cantidad de tickets en cada nivel.
R12. Cantidad de escalamientos manuales y automáticos.
D8 (MDA-7): todos los tickets del período, abiertos y cerrados, por nivel actual; siempre 1, 2 y 3.
D9 (MDA-7): cada cambio de nivel cuenta, subidas y bajadas; manual = con usuario.
"""

from datetime import datetime, timezone


def _crear(cliente, prioridad="media") -> str:
    return cliente.post("/tickets", json={"prioridad": prioridad, "titulo": "Sin acceso"}).json()["id"]


def _escalar(cliente, ticket_id: str, *niveles: int) -> None:
    for nivel in niveles:
        respuesta = cliente.post(f"/tickets/{ticket_id}/escalamiento", json={"nivel": nivel, "motivo": "A mano"})
        assert respuesta.status_code == 200, respuesta.text


def _reporte(cliente, consulta: str = "") -> dict:
    respuesta = cliente.get(f"/reportes/escalamientos{consulta}")
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


def test_r11_cuenta_tickets_por_nivel(cliente):
    _crear(cliente)
    _escalar(cliente, _crear(cliente), 2)
    _escalar(cliente, _crear(cliente), 2, 3)
    cerrado = _crear(cliente)
    _escalar(cliente, cerrado, 2)
    cliente.post(f"/tickets/{cerrado}/asignacion", json={"responsable": "ana"})
    cliente.post(f"/tickets/{cerrado}/respuesta", json={"contenido": "Listo"})
    cliente.post(f"/tickets/{cerrado}/cierre", json={"motivo": "resuelto"})

    assert _reporte(cliente)["tickets_por_nivel"] == {"1": 1, "2": 2, "3": 1}


def test_r11_sin_tickets_muestra_los_tres_niveles_en_0(cliente):
    reporte = _reporte(cliente)

    assert reporte["tickets_por_nivel"] == {"1": 0, "2": 0, "3": 0}
    assert (reporte["escalamientos_manuales"], reporte["escalamientos_automaticos"]) == (0, 0)


def test_r12_cuenta_escalamientos_manuales_y_automaticos(cliente, reloj_vencimientos):
    # Dos manuales: sube y baja.
    _escalar(cliente, _crear(cliente), 2, 1)
    # Uno automático por vencimiento y uno manual que lo baja.
    vencido = _crear(cliente, "critica")
    reloj_vencimientos.avanzar(hours=5)
    cliente.app.state.ticket_service.revisar_vencidos()
    _escalar(cliente, vencido, 1)

    reporte = _reporte(cliente)

    assert (reporte["escalamientos_manuales"], reporte["escalamientos_automaticos"]) == (3, 1)


def test_r11_respeta_el_periodo(cliente, reloj):
    reloj.siguiente = datetime(2026, 12, 14, 10, 0, tzinfo=timezone.utc)
    _escalar(cliente, _crear(cliente), 2, 3)
    reloj.siguiente = datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc)
    _escalar(cliente, _crear(cliente), 2)

    reporte = _reporte(cliente, "?desde=2026-12-15")

    assert reporte["tickets_por_nivel"] == {"1": 0, "2": 1, "3": 0}
    assert reporte["escalamientos_manuales"] == 1
