"""MDA-6 T3 — Escalar los vencidos.

R4. La revisión sube un nivel a cada ticket vencido sin respuesta, en nivel 1 o 2,
    que todavía no escaló automáticamente.
R5. El historial guarda nivel anterior, nivel nuevo, motivo "SLA vencido", hora y ningún usuario.
R7. Un ticket vencido en nivel 3 queda en nivel 3 con la marca de vencido.
R9. Escalar por vencimiento mantiene responsable, prioridad y vencimiento.
D8 (MDA-6): la hora del escalamiento es la de la revisión.

Un ticket de prioridad crítica creado en INICIO vence 4 horas después.
"""

from datetime import timedelta

from conftest import INICIO


def _crear(cliente, prioridad="critica") -> str:
    return cliente.post("/tickets", json={"prioridad": prioridad, "titulo": "Sin acceso"}).json()["id"]


def _escalar(cliente, ticket_id: str, nivel: int) -> None:
    respuesta = cliente.post(f"/tickets/{ticket_id}/escalamiento", json={"nivel": nivel, "motivo": "A mano"})
    assert respuesta.status_code == 200, respuesta.text


def _revisar(cliente) -> None:
    cliente.app.state.ticket_service.revisar_vencidos()


def _ticket(cliente, ticket_id: str) -> dict:
    return cliente.get(f"/tickets/{ticket_id}").json()


def test_r4_revision_sube_un_nivel_al_ticket_vencido(cliente, reloj_vencimientos):
    en_nivel_1 = _crear(cliente)
    en_nivel_2 = _crear(cliente)
    _escalar(cliente, en_nivel_2, 2)

    reloj_vencimientos.avanzar(hours=5)
    _revisar(cliente)

    assert _ticket(cliente, en_nivel_1)["nivel"] == 2
    assert _ticket(cliente, en_nivel_2)["nivel"] == 3


def test_r4_revision_no_escala_tickets_no_vencidos_ni_respondidos(cliente, reloj, reloj_vencimientos, base_sqlite_temporal):
    from uuid import uuid4

    from sqlalchemy import insert

    from mesa_de_ayuda.repository import crear_engine, tickets

    no_vencido = _crear(cliente, "baja")
    respondido_a_tiempo = _crear(cliente)
    cliente.post(f"/tickets/{respondido_a_tiempo}/asignacion", json={"responsable": "ana"})
    cliente.post(f"/tickets/{respondido_a_tiempo}/respuesta", json={"contenido": "Listo"})
    respondido_tarde = _crear(cliente)
    reloj.siguiente = INICIO + timedelta(hours=6)
    cliente.post(f"/tickets/{respondido_tarde}/asignacion", json={"responsable": "ana"})
    cliente.post(f"/tickets/{respondido_tarde}/respuesta", json={"contenido": "Listo, tarde"})
    anterior_a_mda4 = uuid4()
    with crear_engine(base_sqlite_temporal).begin() as conn:
        conn.execute(insert(tickets).values(id=anterior_a_mda4, titulo="Ticket viejo", descripcion=None))

    reloj_vencimientos.avanzar(hours=7)
    _revisar(cliente)

    for ticket_id in (no_vencido, respondido_a_tiempo, respondido_tarde, str(anterior_a_mda4)):
        assert _ticket(cliente, ticket_id)["escalamientos"] == []
    assert _ticket(cliente, respondido_tarde)["vencido"] is True


def test_r5_historial_guarda_sla_vencido_sin_usuario(cliente, reloj_vencimientos):
    ticket_id = _crear(cliente)

    reloj_vencimientos.avanzar(hours=4, minutes=1)
    _revisar(cliente)

    assert _ticket(cliente, ticket_id)["escalamientos"] == [
        {
            "nivel_anterior": 1,
            "nivel_nuevo": 2,
            "motivo": "SLA vencido",
            "escalado_en": "2026-12-15T17:01:00Z",
            "usuario": None,
        }
    ]


def test_r7_ticket_vencido_en_nivel_3_queda_en_3_y_vencido(cliente, reloj_vencimientos):
    ticket_id = _crear(cliente)
    _escalar(cliente, ticket_id, 2)
    _escalar(cliente, ticket_id, 3)
    antes = _ticket(cliente, ticket_id)["escalamientos"]

    reloj_vencimientos.avanzar(hours=5)
    _revisar(cliente)

    ticket = _ticket(cliente, ticket_id)
    assert (ticket["nivel"], ticket["vencido"], ticket["escalamientos"]) == (3, True, antes)


def test_r9_escalar_por_vencimiento_mantiene_responsable_prioridad_y_vencimiento(cliente, reloj_vencimientos):
    ticket_id = _crear(cliente)
    cliente.post(f"/tickets/{ticket_id}/asignacion", json={"responsable": "bruno"})
    reloj_vencimientos.avanzar(hours=5)
    antes = _ticket(cliente, ticket_id)

    _revisar(cliente)

    despues = _ticket(cliente, ticket_id)
    campos = ("responsable", "asignaciones", "prioridad", "creado_en", "vence_en", "estado", "respuesta", "vencido")
    assert {campo: despues[campo] for campo in campos} == {campo: antes[campo] for campo in campos}
    assert despues["nivel"] == 2
