"""MDA-6 T2 — Marca de vencido.

R1. Mientras un ticket no tiene respuesta y su vencimiento ya pasó, está vencido.
R2. Respondido después del vencimiento, mantiene la marca, también después de cerrarlo.
R3. Respondido antes del vencimiento, queda sin marca.
R10. Obtener y listar devuelven si el ticket está vencido.
D1 (MDA-6): la marca se deduce al consultar. D2: justo en el vencimiento es a tiempo.

Un ticket de prioridad crítica creado en INICIO vence 4 horas después.
"""

from datetime import timedelta

from conftest import INICIO

PLAZO_CRITICA = timedelta(hours=4)


def _crear(cliente, prioridad="critica") -> str:
    return cliente.post("/tickets", json={"prioridad": prioridad, "titulo": "Sin acceso"}).json()["id"]


def _responder(cliente, ticket_id: str) -> None:
    cliente.post(f"/tickets/{ticket_id}/asignacion", json={"responsable": "ana"})
    cliente.post(f"/tickets/{ticket_id}/respuesta", json={"contenido": "Ya tenés acceso"})


def _vencido(cliente, ticket_id: str) -> bool:
    return cliente.get(f"/tickets/{ticket_id}").json()["vencido"]


def test_r1_ticket_sin_respuesta_pasado_el_vencimiento_esta_vencido(cliente, reloj_vencimientos):
    ticket_id = _crear(cliente)

    reloj_vencimientos.avanzar(hours=4, minutes=1)

    assert _vencido(cliente, ticket_id) is True


def test_r1_justo_en_el_vencimiento_no_esta_vencido(cliente, reloj_vencimientos):
    ticket_id = _crear(cliente)

    reloj_vencimientos.avanzar(hours=4)

    assert _vencido(cliente, ticket_id) is False


def test_r2_respondido_tarde_sigue_vencido(cliente, reloj, reloj_vencimientos):
    ticket_id = _crear(cliente)
    # La asignación y la respuesta llegan después del vencimiento.
    reloj.siguiente = INICIO + PLAZO_CRITICA + timedelta(minutes=30)
    _responder(cliente, ticket_id)

    reloj_vencimientos.avanzar(days=10)

    assert _vencido(cliente, ticket_id) is True


def test_r2_respondido_tarde_y_cerrado_sigue_vencido(cliente, reloj, reloj_vencimientos):
    ticket_id = _crear(cliente)
    reloj.siguiente = INICIO + PLAZO_CRITICA + timedelta(minutes=30)
    _responder(cliente, ticket_id)
    cliente.post(f"/tickets/{ticket_id}/cierre", json={"motivo": "resuelto"})

    reloj_vencimientos.avanzar(days=10)

    ticket = cliente.get(f"/tickets/{ticket_id}").json()
    assert (ticket["estado"], ticket["vencido"]) == ("cerrado", True)


def test_r3_respondido_a_tiempo_no_queda_vencido(cliente, reloj_vencimientos):
    ticket_id = _crear(cliente)
    _responder(cliente, ticket_id)

    reloj_vencimientos.avanzar(days=10)

    assert _vencido(cliente, ticket_id) is False


def test_r3_respondido_justo_en_el_vencimiento_no_queda_vencido(cliente, reloj, reloj_vencimientos):
    ticket_id = _crear(cliente)
    # La asignación usa un minuto antes; la respuesta llega justo en el vencimiento (D2).
    reloj.siguiente = INICIO + PLAZO_CRITICA - timedelta(minutes=1)
    _responder(cliente, ticket_id)

    reloj_vencimientos.avanzar(days=10)

    assert _vencido(cliente, ticket_id) is False


def test_r1_cambiar_a_prioridad_con_plazo_mas_largo_quita_la_marca(cliente, reloj_vencimientos):
    ticket_id = _crear(cliente)
    reloj_vencimientos.avanzar(hours=5)
    assert _vencido(cliente, ticket_id) is True

    cliente.put(f"/tickets/{ticket_id}/prioridad", json={"prioridad": "baja"})

    assert _vencido(cliente, ticket_id) is False


def test_r10_listar_devuelve_la_marca(cliente, reloj_vencimientos):
    critico = _crear(cliente, "critica")
    bajo = _crear(cliente, "baja")

    reloj_vencimientos.avanzar(hours=5)

    marcas = {ticket["id"]: ticket["vencido"] for ticket in cliente.get("/tickets").json()}
    assert marcas == {critico: True, bajo: False}
