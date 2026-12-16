"""MDA-2 — Responder un ticket.

R7. Responder un ticket asignado que todavía no tiene respuesta.
R8. Rechazar la respuesta a un ticket sin responsable.
R9. Rechazar una segunda respuesta.
R10. Rechazar la respuesta a un ticket inexistente.
R11. Rechazar una respuesta sin contenido.
R15. Obtener un ticket respondido devuelve su respuesta.

El reloj de prueba da hora(0) a la creación (MDA-4), hora(1) a la asignación y hora(2) a la respuesta.
"""

from datetime import datetime, timezone
from uuid import uuid4

import pytest
from conftest import hora

from mesa_de_ayuda.repository import RespuestaDuplicada, SqlTicketRepository, crear_engine
from mesa_de_ayuda.schemas import TicketCreate
from mesa_de_ayuda.service import OperacionNoPermitida, TicketService


def _crear(cliente) -> str:
    return cliente.post("/tickets", json={"prioridad": "media", "titulo": "No anda el correo"}).json()["id"]


def _crear_asignado(cliente) -> str:
    ticket_id = _crear(cliente)
    cliente.post(f"/tickets/{ticket_id}/asignacion", json={"responsable": "ana"})
    return ticket_id


def _responder(cliente, ticket_id: str, contenido: str):
    return cliente.post(f"/tickets/{ticket_id}/respuesta", json={"contenido": contenido})


# T5 — R7, R8, R10, R11 y R15


def test_r7_responde_ticket_asignado(cliente):
    ticket_id = _crear_asignado(cliente)

    response = _responder(cliente, ticket_id, "Reiniciá el router")

    assert response.status_code == 201
    assert response.json()["id"] == ticket_id
    assert response.json()["respuesta"] == {
        "contenido": "Reiniciá el router",
        "respondido_en": hora(2),
        "editado_en": None,
    }


def test_r8_responder_sin_responsable_devuelve_409_sin_cambios(cliente):
    ticket_id = _crear(cliente)

    response = _responder(cliente, ticket_id, "Reiniciá el router")

    assert response.status_code == 409
    assert cliente.get(f"/tickets/{ticket_id}").json()["respuesta"] is None


def test_r10_responder_ticket_inexistente_devuelve_404(cliente):
    assert _responder(cliente, "00000000-0000-0000-0000-000000000000", "Hola").status_code == 404
    assert _responder(cliente, "abc", "Hola").status_code == 404


def test_r11_responder_sin_contenido_devuelve_422_sin_cambios(cliente):
    ticket_id = _crear_asignado(cliente)

    sin_campo = cliente.post(f"/tickets/{ticket_id}/respuesta", json={})
    vacio = _responder(cliente, ticket_id, "")
    espacios = _responder(cliente, ticket_id, "   ")

    assert [sin_campo.status_code, vacio.status_code, espacios.status_code] == [422, 422, 422]
    assert cliente.get(f"/tickets/{ticket_id}").json()["respuesta"] is None


def test_r15_obtener_devuelve_la_respuesta(cliente):
    ticket_id = _crear_asignado(cliente)
    respondido = _responder(cliente, ticket_id, "Reiniciá el router").json()

    ticket = cliente.get(f"/tickets/{ticket_id}").json()

    assert ticket == respondido
    assert ticket["respuesta"]["contenido"] == "Reiniciá el router"


# T6 — R9: una sola respuesta


def test_r9_segunda_respuesta_devuelve_409_sin_cambios(cliente):
    ticket_id = _crear_asignado(cliente)
    primera = _responder(cliente, ticket_id, "Reiniciá el router").json()

    response = _responder(cliente, ticket_id, "Otra respuesta")

    assert response.status_code == 409
    assert cliente.get(f"/tickets/{ticket_id}").json() == primera


def test_r9_la_base_rechaza_una_segunda_respuesta(base_sqlite_temporal):
    # D10 de MDA-2: aunque dos pedidos pasen a la vez el control del servicio,
    # la base no guarda una segunda respuesta.
    repositorio = SqlTicketRepository(crear_engine(base_sqlite_temporal))
    ticket_id = uuid4()
    ahora = datetime(2026, 12, 15, 13, 0, tzinfo=timezone.utc)
    repositorio.add(ticket_id, "Ticket", None, "media", ahora, ahora)
    repositorio.add_respuesta(ticket_id, "Primera", ahora)

    with pytest.raises(RespuestaDuplicada):
        repositorio.add_respuesta(ticket_id, "Segunda", ahora)

    assert repositorio.get(ticket_id)["respuesta"]["contenido"] == "Primera"


class _RepositorioConCarrera(SqlTicketRepository):
    """Simula otro pedido que responde justo antes de guardar."""

    def add_respuesta(self, ticket_id, contenido, respondido_en):
        super().add_respuesta(ticket_id, "Respuesta del otro pedido", respondido_en)
        super().add_respuesta(ticket_id, contenido, respondido_en)


def test_r9_respuestas_simultaneas_devuelven_409(base_sqlite_temporal, reloj):
    servicio = TicketService(
        _RepositorioConCarrera(crear_engine(base_sqlite_temporal)), responsables=("ana",), reloj=reloj
    )
    ticket = servicio.create(TicketCreate(titulo="Ticket", prioridad="media"))
    servicio.asignar(str(ticket.id), "ana")

    with pytest.raises(OperacionNoPermitida):
        servicio.responder(str(ticket.id), "Mi respuesta")

    assert servicio.get(str(ticket.id)).respuesta.contenido == "Respuesta del otro pedido"
