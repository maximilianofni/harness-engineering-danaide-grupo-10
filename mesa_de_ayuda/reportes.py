"""Reportes para operaciones (MDA-7).

Se calculan al pedirlos, a partir de los tickets del servicio de tickets, ya
completos con estado, nivel, escalamientos y marca de vencido (D12 de MDA-7).
No se guardan.
"""

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone

from mesa_de_ayuda.schemas import Ticket
from mesa_de_ayuda.service import DatosInvalidos, TicketService


@dataclass(frozen=True)
class Periodo:
    """Período por día de creación, en UTC, con las dos fechas inclusivas (D3 de MDA-7)."""

    desde: date | None = None
    hasta: date | None = None

    def __post_init__(self) -> None:
        if self.desde and self.hasta and self.desde > self.hasta:
            # D4 de MDA-7.
            raise DatosInvalidos("La fecha desde no puede ser posterior a la fecha hasta")

    @property
    def pedido(self) -> bool:
        return self.desde is not None or self.hasta is not None

    def incluye(self, ticket: Ticket) -> bool:
        if not self.pedido:
            # Sin fechas, todos los tickets (R4 de MDA-7).
            return True
        # Sin fecha de creación no se sabe si entra en el período (D5 de MDA-7).
        if ticket.creado_en is None:
            return False
        if self.desde and ticket.creado_en < _inicio_del_dia(self.desde):
            return False
        # `hasta` incluye todo ese día: se compara con el inicio del día siguiente.
        if self.hasta and ticket.creado_en >= _inicio_del_dia(self.hasta + timedelta(days=1)):
            return False
        return True

    def a_dict(self) -> dict:
        return {
            "desde": self.desde.isoformat() if self.desde else None,
            "hasta": self.hasta.isoformat() if self.hasta else None,
        }


class ReporteService:
    def __init__(self, ticket_service: TicketService) -> None:
        self._ticket_service = ticket_service

    def resumen(self, periodo: Periodo) -> dict:
        tickets = self._tickets(periodo)
        cerrados = sum(1 for ticket in tickets if ticket.estado == "cerrado")
        return {
            "periodo": periodo.a_dict(),
            "total": len(tickets),
            "abiertos": len(tickets) - cerrados,
            "cerrados": cerrados,
        }

    def _tickets(self, periodo: Periodo) -> list[Ticket]:
        # Datos del momento (R1 de MDA-7), filtrados por período (R3 de MDA-7).
        return [ticket for ticket in self._ticket_service.list() if periodo.incluye(ticket)]


def _inicio_del_dia(dia: date) -> datetime:
    return datetime.combine(dia, time.min, tzinfo=timezone.utc)
