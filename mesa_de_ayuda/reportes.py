"""Reportes para operaciones (MDA-7).

Se calculan al pedirlos, a partir de los tickets del servicio de tickets, ya
completos con estado, nivel, escalamientos y marca de vencido (D12 de MDA-7).
No se guardan.
"""

from mesa_de_ayuda.schemas import Ticket
from mesa_de_ayuda.service import TicketService


class ReporteService:
    def __init__(self, ticket_service: TicketService) -> None:
        self._ticket_service = ticket_service

    def resumen(self) -> dict:
        tickets = self._tickets()
        cerrados = sum(1 for ticket in tickets if ticket.estado == "cerrado")
        return {"total": len(tickets), "abiertos": len(tickets) - cerrados, "cerrados": cerrados}

    def _tickets(self) -> list[Ticket]:
        # Datos del momento (R1 de MDA-7).
        return self._ticket_service.list()
