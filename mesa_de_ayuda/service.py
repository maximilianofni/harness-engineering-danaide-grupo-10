"""Reglas de negocio de tickets."""

from collections.abc import Callable
from datetime import datetime
from uuid import UUID, uuid4

from mesa_de_ayuda.repository import SqlTicketRepository
from mesa_de_ayuda.schemas import Ticket, TicketCreate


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
        # Un ID con formato inválido no existe: se responde igual que un ID inexistente (D4).
        try:
            ticket_id = UUID(raw_id)
        except ValueError:
            return None
        return self._buscar(ticket_id)

    def asignar(self, raw_id: str, responsable: str) -> Ticket:
        ticket_id = UUID(raw_id)
        self._repository.add_asignacion(ticket_id, responsable, self._reloj())
        return self._buscar(ticket_id)

    def _buscar(self, ticket_id: UUID) -> Ticket | None:
        fila = self._repository.get(ticket_id)
        return _a_ticket(fila) if fila else None


def _a_ticket(fila: dict) -> Ticket:
    historial = fila["asignaciones"]
    # El responsable actual es el de la última asignación (D4 de MDA-2).
    responsable = historial[-1]["responsable"] if historial else None
    return Ticket(**fila, responsable=responsable)
