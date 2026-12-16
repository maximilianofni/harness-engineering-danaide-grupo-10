"""MDA-5 T4 — No escalar después de responder.

R5. Cambiar el nivel de un ticket que ya tiene respuesta se rechaza sin modificar el ticket.
D7 (MDA-5): si dos pedidos escalan a la vez desde el mismo nivel, el segundo recibe 409.
"""

import pytest

from mesa_de_ayuda.repository import SqlTicketRepository, crear_engine
from mesa_de_ayuda.schemas import TicketCreate
from mesa_de_ayuda.service import OperacionNoPermitida, TicketService


def _crear_respondido(cliente) -> str:
    ticket_id = cliente.post("/tickets", json={"prioridad": "media", "titulo": "Sin acceso"}).json()["id"]
    cliente.post(f"/tickets/{ticket_id}/asignacion", json={"responsable": "ana"})
    cliente.post(f"/tickets/{ticket_id}/respuesta", json={"contenido": "Ya tenés acceso"})
    return ticket_id


def _rechazo_sin_cambios(cliente, ticket_id: str) -> dict:
    antes = cliente.get(f"/tickets/{ticket_id}").json()

    response = cliente.post(f"/tickets/{ticket_id}/escalamiento", json={"nivel": 2, "motivo": "Requiere acceso"})

    assert response.status_code == 409
    assert cliente.get(f"/tickets/{ticket_id}").json() == antes
    return response.json()


def test_r5_escalar_ticket_respondido_devuelve_409_sin_cambios(cliente):
    ticket_id = _crear_respondido(cliente)

    error = _rechazo_sin_cambios(cliente, ticket_id)

    assert error == {"detail": "El ticket ya tiene respuesta: no se puede cambiar el nivel"}


def test_r5_escalar_ticket_cerrado_devuelve_409(cliente):
    ticket_id = _crear_respondido(cliente)
    cliente.post(f"/tickets/{ticket_id}/cierre", json={"motivo": "resuelto"})

    _rechazo_sin_cambios(cliente, ticket_id)


class _RepositorioConCarrera(SqlTicketRepository):
    """Simula otro pedido que escala desde el mismo nivel justo antes de guardar."""

    def add_escalamiento(self, ticket_id, numero, nivel_anterior, nivel_nuevo, motivo, escalado_en, usuario):
        super().add_escalamiento(
            ticket_id, numero, nivel_anterior, nivel_nuevo, "Escalamiento del otro pedido", escalado_en, "martin"
        )
        super().add_escalamiento(ticket_id, numero, nivel_anterior, nivel_nuevo, motivo, escalado_en, usuario)


def test_r2_escalamientos_simultaneos_devuelven_409(base_sqlite_temporal, reloj):
    # D7 de MDA-5: la base asegura un solo escalamiento con cada número de orden por ticket.
    servicio = TicketService(_RepositorioConCarrera(crear_engine(base_sqlite_temporal)), responsables=(), reloj=reloj)
    ticket = servicio.create(TicketCreate(titulo="Ticket", prioridad="media"))

    with pytest.raises(OperacionNoPermitida):
        servicio.escalar(str(ticket.id), 2, "Requiere acceso", "sofia")

    escalamientos = servicio.get(str(ticket.id)).escalamientos
    assert [(e.nivel_nuevo, e.motivo) for e in escalamientos] == [(2, "Escalamiento del otro pedido")]
