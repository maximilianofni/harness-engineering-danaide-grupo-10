"""MDA-7 T3 — Cumplimiento del SLA.

R7. Por prioridad y total: respondidos a tiempo, tarde, vencidos sin respuesta y porcentaje.
R8. Por prioridad y total: promedio de horas desde la creación hasta la respuesta.
R9. Los tickets sin prioridad ni vencimiento (anteriores a MDA-4) quedan fuera.
D1 (MDA-7): porcentaje = a tiempo ÷ (a tiempo + tarde + vencidos sin respuesta) × 100, un decimal.
D2 (MDA-7): promedio solo de los respondidos, un decimal; sin respondidos → null.
D6 (MDA-7): siempre las cuatro prioridades.

Plazos: crítica 4 h, alta 8 h, media 24 h, baja 72 h.
"""

from datetime import datetime, timedelta, timezone

from conftest import INICIO

PRIORIDADES = ("critica", "alta", "media", "baja")
VACIO = {
    "a_tiempo": 0,
    "tarde": 0,
    "vencidos_sin_respuesta": 0,
    "cumplimiento_porcentaje": None,
    "promedio_horas_respuesta": None,
}


def _crear(cliente, reloj, prioridad: str, creado_en: datetime = INICIO) -> str:
    reloj.siguiente = creado_en
    return cliente.post("/tickets", json={"prioridad": prioridad, "titulo": "Sin acceso"}).json()["id"]


def _responder(cliente, reloj, ticket_id: str, respondido_en: datetime) -> None:
    # La asignación usa un minuto antes; la respuesta, `respondido_en`.
    reloj.siguiente = respondido_en - timedelta(minutes=1)
    cliente.post(f"/tickets/{ticket_id}/asignacion", json={"responsable": "ana"})
    assert cliente.post(f"/tickets/{ticket_id}/respuesta", json={"contenido": "Listo"}).status_code == 201


def _sla(cliente, consulta: str = "") -> dict:
    respuesta = cliente.get(f"/reportes/sla{consulta}")
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


def _escenario_critica(cliente, reloj, reloj_vencimientos) -> None:
    """Crítica: uno a tiempo (1 h), uno tarde (5 h), uno vencido sin respuesta. Baja: uno en plazo."""
    a_tiempo = _crear(cliente, reloj, "critica")
    tarde = _crear(cliente, reloj, "critica")
    _crear(cliente, reloj, "critica")
    _crear(cliente, reloj, "baja")
    _responder(cliente, reloj, a_tiempo, INICIO + timedelta(hours=1))
    _responder(cliente, reloj, tarde, INICIO + timedelta(hours=5))
    reloj_vencimientos.avanzar(hours=6)


def test_r7_cuenta_a_tiempo_tarde_y_vencidos_por_prioridad(cliente, reloj, reloj_vencimientos):
    _escenario_critica(cliente, reloj, reloj_vencimientos)

    critica = _sla(cliente)["por_prioridad"]["critica"]

    assert (critica["a_tiempo"], critica["tarde"], critica["vencidos_sin_respuesta"]) == (1, 1, 1)


def test_r7_porcentaje_de_cumplimiento(cliente, reloj, reloj_vencimientos):
    _escenario_critica(cliente, reloj, reloj_vencimientos)

    reporte = _sla(cliente)

    # 1 a tiempo de 3 que ya se sabe si cumplieron: 33,3 %.
    assert reporte["por_prioridad"]["critica"]["cumplimiento_porcentaje"] == 33.3
    # El de prioridad baja sigue en plazo: no cuenta (D1).
    assert reporte["por_prioridad"]["baja"] == VACIO


def test_r7_sin_tickets_porcentaje_null_y_cuatro_prioridades(cliente):
    reporte = _sla(cliente)

    assert reporte["por_prioridad"] == {prioridad: VACIO for prioridad in PRIORIDADES}
    assert list(reporte["por_prioridad"]) == list(PRIORIDADES)
    assert reporte["total"] == VACIO
    assert reporte["periodo"] == {"desde": None, "hasta": None}


def test_r7_total_suma_las_prioridades(cliente, reloj, reloj_vencimientos):
    _escenario_critica(cliente, reloj, reloj_vencimientos)
    # Alta: uno a tiempo, respondido a las 3 h.
    alta = _crear(cliente, reloj, "alta")
    _responder(cliente, reloj, alta, INICIO + timedelta(hours=3))

    total = _sla(cliente)["total"]

    assert total == {
        "a_tiempo": 2,
        "tarde": 1,
        "vencidos_sin_respuesta": 1,
        "cumplimiento_porcentaje": 50.0,
        # (1 + 5 + 3) / 3 = 3 horas.
        "promedio_horas_respuesta": 3.0,
    }


def test_r8_promedio_de_horas_de_respuesta(cliente, reloj, reloj_vencimientos):
    _escenario_critica(cliente, reloj, reloj_vencimientos)
    media = _crear(cliente, reloj, "media")
    _responder(cliente, reloj, media, INICIO + timedelta(minutes=20))

    por_prioridad = _sla(cliente)["por_prioridad"]

    # Crítica: (1 + 5) / 2 = 3 horas. Media: 20 minutos = 0,3 horas. Baja: sin respondidos.
    assert por_prioridad["critica"]["promedio_horas_respuesta"] == 3.0
    assert por_prioridad["media"]["promedio_horas_respuesta"] == 0.3
    assert por_prioridad["baja"]["promedio_horas_respuesta"] is None


def test_r9_tickets_anteriores_a_mda4_no_cuentan(cliente, reloj_vencimientos, base_sqlite_temporal):
    # Un ticket viejo, sin SLA, con respuesta guardada.
    from uuid import uuid4

    from sqlalchemy import insert

    from mesa_de_ayuda.repository import crear_engine, respuestas, tickets

    ticket_id = uuid4()
    with crear_engine(base_sqlite_temporal).begin() as conn:
        conn.execute(insert(tickets).values(id=ticket_id, titulo="Ticket viejo", descripcion=None))
        conn.execute(insert(respuestas).values(ticket_id=ticket_id, contenido="Listo", respondido_en=INICIO))
    reloj_vencimientos.avanzar(days=30)

    reporte = _sla(cliente)

    assert reporte["total"] == VACIO
    assert cliente.get("/reportes/resumen").json()["total"] == 1


def test_r3_sla_respeta_el_periodo(cliente, reloj, reloj_vencimientos):
    dia_14 = datetime(2026, 12, 14, 10, 0, tzinfo=timezone.utc)
    dia_15 = datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc)
    del_14 = _crear(cliente, reloj, "critica", dia_14)
    del_15 = _crear(cliente, reloj, "critica", dia_15)
    _responder(cliente, reloj, del_14, dia_14 + timedelta(hours=1))
    _responder(cliente, reloj, del_15, dia_15 + timedelta(hours=6))

    reporte = _sla(cliente, "?desde=2026-12-15&hasta=2026-12-15")

    assert reporte["periodo"] == {"desde": "2026-12-15", "hasta": "2026-12-15"}
    assert (reporte["total"]["a_tiempo"], reporte["total"]["tarde"]) == (0, 1)
