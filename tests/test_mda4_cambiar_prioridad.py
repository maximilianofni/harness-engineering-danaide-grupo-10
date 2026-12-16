"""MDA-4 — Cambiar la prioridad de un ticket.

R4. Cambiar la prioridad de un ticket sin respuesta y recalcular el vencimiento desde la creación.
R5. Rechazar el cambio si el ticket ya tiene respuesta.
R6. Rechazar el cambio si el ticket no existe.
R7. Rechazar el cambio sin prioridad o con una prioridad fuera de la lista.

El reloj de prueba da hora(0) a la creación del ticket.
"""

from datetime import timedelta

from conftest import INICIO


def _iso(momento) -> str:
    return momento.isoformat().replace("+00:00", "Z")


def _crear(cliente, prioridad: str = "baja") -> str:
    return cliente.post("/tickets", json={"titulo": "Disco lleno", "prioridad": prioridad}).json()["id"]


def _cambiar(cliente, ticket_id: str, **datos):
    return cliente.put(f"/tickets/{ticket_id}/prioridad", json=datos)


# T4 — R4, R6 y R7


def test_r4_cambiar_prioridad_recalcula_vencimiento_desde_la_creacion(cliente):
    ticket_id = _crear(cliente, "baja")

    response = _cambiar(cliente, ticket_id, prioridad="critica")

    assert response.status_code == 200
    ticket = response.json()
    assert ticket["prioridad"] == "critica"
    assert ticket["vence_en"] == _iso(INICIO + timedelta(hours=4))
    assert cliente.get(f"/tickets/{ticket_id}").json() == ticket


def test_r4_cambiar_prioridad_de_ticket_asignado_sin_respuesta(cliente):
    ticket_id = _crear(cliente, "media")
    cliente.post(f"/tickets/{ticket_id}/asignacion", json={"responsable": "ana"})

    response = _cambiar(cliente, ticket_id, prioridad="alta")

    assert response.status_code == 200
    assert response.json()["vence_en"] == _iso(INICIO + timedelta(hours=8))
    assert response.json()["responsable"] == "ana"


def test_r6_cambiar_prioridad_de_ticket_inexistente_devuelve_404(cliente):
    response = _cambiar(cliente, "00000000-0000-0000-0000-000000000000", prioridad="alta")

    assert response.status_code == 404


def test_r7_cambiar_sin_prioridad_devuelve_422_sin_cambios(cliente):
    ticket_id = _crear(cliente)
    antes = cliente.get(f"/tickets/{ticket_id}").json()

    response = _cambiar(cliente, ticket_id)

    assert response.status_code == 422
    assert cliente.get(f"/tickets/{ticket_id}").json() == antes


def test_r7_cambiar_a_prioridad_fuera_de_la_lista_devuelve_422_sin_cambios(cliente):
    ticket_id = _crear(cliente)
    antes = cliente.get(f"/tickets/{ticket_id}").json()

    response = _cambiar(cliente, ticket_id, prioridad="urgente")

    assert response.status_code == 422
    assert cliente.get(f"/tickets/{ticket_id}").json() == antes


# T5 — R5 y tickets anteriores a MDA-4


def _crear_respondido(cliente) -> str:
    ticket_id = _crear(cliente)
    cliente.post(f"/tickets/{ticket_id}/asignacion", json={"responsable": "ana"})
    cliente.post(f"/tickets/{ticket_id}/respuesta", json={"contenido": "Liberé espacio"})
    return ticket_id


def test_r5_cambiar_prioridad_de_ticket_respondido_devuelve_409_sin_cambios(cliente):
    ticket_id = _crear_respondido(cliente)
    antes = cliente.get(f"/tickets/{ticket_id}").json()

    response = _cambiar(cliente, ticket_id, prioridad="critica")

    assert response.status_code == 409
    assert cliente.get(f"/tickets/{ticket_id}").json() == antes


def test_r5_cambiar_prioridad_de_ticket_cerrado_devuelve_409(cliente):
    ticket_id = _crear_respondido(cliente)
    cliente.post(f"/tickets/{ticket_id}/cierre", json={"motivo": "resuelto"})
    antes = cliente.get(f"/tickets/{ticket_id}").json()

    response = _cambiar(cliente, ticket_id, prioridad="critica")

    assert response.status_code == 409
    assert cliente.get(f"/tickets/{ticket_id}").json() == antes


def test_ticket_anterior_a_mda4_devuelve_nulos_y_no_cambia_prioridad(cliente, base_sqlite_temporal):
    # D8 de MDA-4: un ticket guardado sin SLA, como los creados antes de MDA-4.
    from uuid import uuid4

    from sqlalchemy import insert

    from mesa_de_ayuda.repository import crear_engine, tickets

    ticket_id = uuid4()
    with crear_engine(base_sqlite_temporal).begin() as conn:
        conn.execute(insert(tickets).values(id=ticket_id, titulo="Ticket viejo", descripcion=None))

    ticket = cliente.get(f"/tickets/{ticket_id}").json()
    assert (ticket["prioridad"], ticket["creado_en"], ticket["vence_en"]) == (None, None, None)

    response = _cambiar(cliente, str(ticket_id), prioridad="alta")

    assert response.status_code == 409
    assert cliente.get(f"/tickets/{ticket_id}").json() == ticket
