"""Reglas de negocio de tickets."""

from collections.abc import Callable
from datetime import datetime
from uuid import UUID, uuid4

from mesa_de_ayuda.repository import SqlTicketRepository
from mesa_de_ayuda.schemas import Ticket, TicketCreate


class ErrorDeNegocio(Exception):
    """Rechazo de una operación. Ningún rechazo modifica el ticket (D5 de MDA-2)."""

    status_code = 400


class TicketNoEncontrado(ErrorDeNegocio):
    status_code = 404

    def __init__(self) -> None:
        super().__init__("Ticket no encontrado")


class DatosInvalidos(ErrorDeNegocio):
    status_code = 422


class OperacionNoPermitida(ErrorDeNegocio):
    """El estado del ticket no permite la operación."""

    status_code = 409


class TicketService:
    def __init__(
        self,
        repository: SqlTicketRepository,
        responsables: tuple[str, ...],
        reloj: Callable[[], datetime],
    ) -> None:
        self._repository = repository
        self._responsables = responsables
        self._reloj = reloj

    def create(self, data: TicketCreate) -> Ticket:
        ticket_id = uuid4()
        self._repository.add(ticket_id, data.titulo, data.descripcion)
        return self._buscar(ticket_id)

    def list(self) -> list[Ticket]:
        return [_a_ticket(fila) for fila in self._repository.list()]

    def get(self, raw_id: str) -> Ticket | None:
        ticket_id = _parsear_id(raw_id)
        return self._buscar(ticket_id) if ticket_id else None

    def asignar(self, raw_id: str, responsable: str) -> Ticket:
        ticket = self._existente(raw_id)
        # Solo responsables de la lista conocida, comparados exacto (D1 y D2 de MDA-2).
        if responsable not in self._responsables:
            raise DatosInvalidos("El responsable no está en la lista de responsables conocidos")
        self._repository.add_asignacion(ticket.id, responsable, self._reloj())
        return self._buscar(ticket.id)

    def responder(self, raw_id: str, contenido: str) -> Ticket:
        ticket = self._existente(raw_id)
        # Primero se asigna y después se responde (decisión del 2026-12-11).
        if ticket.responsable is None:
            raise OperacionNoPermitida("El ticket no tiene responsable: primero hay que asignarlo")
        self._repository.add_respuesta(ticket.id, contenido, self._reloj())
        return self._buscar(ticket.id)

    def _existente(self, raw_id: str) -> Ticket:
        ticket = self.get(raw_id)
        if ticket is None:
            raise TicketNoEncontrado()
        return ticket

    def _buscar(self, ticket_id: UUID) -> Ticket | None:
        fila = self._repository.get(ticket_id)
        return _a_ticket(fila) if fila else None


def _parsear_id(raw_id: str) -> UUID | None:
    # Un ID con formato inválido no existe: se responde igual que un ID inexistente (D4 de MDA-1).
    try:
        return UUID(raw_id)
    except ValueError:
        return None


def _a_ticket(fila: dict) -> Ticket:
    historial = fila["asignaciones"]
    # El responsable actual es el de la última asignación (D4 de MDA-2).
    responsable = historial[-1]["responsable"] if historial else None
    return Ticket(**fila, responsable=responsable)
