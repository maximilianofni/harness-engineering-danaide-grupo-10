"""Reportes para operaciones (MDA-7).

Se calculan al pedirlos, a partir de los tickets del servicio de tickets, ya
completos con estado, nivel, escalamientos y marca de vencido (D12 de MDA-7).
No se guardan.
"""

from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone

from mesa_de_ayuda.config import PRIORIDADES
from mesa_de_ayuda.schemas import Ticket
from mesa_de_ayuda.service import NIVEL_INICIAL, NIVEL_MAXIMO, DatosInvalidos, TicketService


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
    def __init__(
        self,
        ticket_service: TicketService,
        motivos_cierre: tuple[str, ...] = (),
        responsables: tuple[str, ...] = (),
    ) -> None:
        self._ticket_service = ticket_service
        self._motivos_cierre = motivos_cierre
        self._responsables = responsables

    def resumen(self, periodo: Periodo) -> dict:
        tickets = self._tickets(periodo)
        cerrados = sum(1 for ticket in tickets if ticket.estado == "cerrado")
        return {
            "periodo": periodo.a_dict(),
            "total": len(tickets),
            "abiertos": len(tickets) - cerrados,
            "cerrados": cerrados,
        }

    def sla(self, periodo: Periodo) -> dict:
        # Los tickets sin prioridad (anteriores a MDA-4) no tienen plazo: quedan fuera (R9 de MDA-7).
        tickets = [ticket for ticket in self._tickets(periodo) if ticket.prioridad is not None]
        return {
            "periodo": periodo.a_dict(),
            # Siempre las cuatro prioridades, en el orden de la lista (D6 de MDA-7).
            "por_prioridad": {
                prioridad: _cumplimiento([ticket for ticket in tickets if ticket.prioridad == prioridad])
                for prioridad in PRIORIDADES
            },
            "total": _cumplimiento(tickets),
        }

    def motivos_cierre(self, periodo: Periodo) -> dict:
        usados = Counter(ticket.cierre.motivo for ticket in self._tickets(periodo) if ticket.cierre is not None)
        # Los de la configuración, en su orden y con 0 si no se usaron; después, en orden
        # alfabético, los que se usaron pero ya no están en la configuración (D7 de MDA-7).
        anteriores = sorted(motivo for motivo in usados if motivo not in self._motivos_cierre)
        return {
            "periodo": periodo.a_dict(),
            "motivos": {motivo: usados[motivo] for motivo in (*self._motivos_cierre, *anteriores)},
        }

    def escalamientos(self, periodo: Periodo) -> dict:
        tickets = self._tickets(periodo)
        niveles = Counter(ticket.nivel for ticket in tickets)
        # Cada cambio de nivel, subidas y bajadas. Sin usuario es automático (D9 de MDA-7, D4 de MDA-6).
        historial = [escalamiento for ticket in tickets for escalamiento in ticket.escalamientos]
        automaticos = sum(1 for escalamiento in historial if escalamiento.usuario is None)
        return {
            "periodo": periodo.a_dict(),
            # Todos los tickets del período, abiertos y cerrados; siempre los tres niveles (D8 de MDA-7).
            "tickets_por_nivel": {str(nivel): niveles[nivel] for nivel in range(NIVEL_INICIAL, NIVEL_MAXIMO + 1)},
            "escalamientos_manuales": len(historial) - automaticos,
            "escalamientos_automaticos": automaticos,
        }

    def carga_por_responsable(self, periodo: Periodo) -> dict:
        # Solo tickets abiertos, por responsable actual (D10 de MDA-7).
        abiertos = [ticket for ticket in self._tickets(periodo) if ticket.estado == "abierto"]
        con_responsable = [ticket for ticket in abiertos if ticket.responsable is not None]
        # Los de la configuración, con 0 si no tienen tickets; después, en orden alfabético,
        # los que tienen tickets pero ya no están en la configuración (D10 de MDA-7).
        anteriores = sorted(
            {ticket.responsable for ticket in con_responsable} - set(self._responsables)
        )
        return {
            "periodo": periodo.a_dict(),
            "responsables": {
                nombre: _carga([ticket for ticket in con_responsable if ticket.responsable == nombre])
                for nombre in (*self._responsables, *anteriores)
            },
            # Los abiertos sin responsable van aparte, para que no se pierdan (D10 de MDA-7).
            "sin_responsable": _carga([ticket for ticket in abiertos if ticket.responsable is None]),
        }

    def _tickets(self, periodo: Periodo) -> list[Ticket]:
        # Datos del momento (R1 de MDA-7), filtrados por período (R3 de MDA-7).
        return [ticket for ticket in self._ticket_service.list() if periodo.incluye(ticket)]


def _cumplimiento(tickets: list[Ticket]) -> dict:
    a_tiempo = tarde = vencidos_sin_respuesta = 0
    horas_de_respuesta: list[float] = []
    for ticket in tickets:
        if ticket.respuesta is not None:
            # Justo en el vencimiento es a tiempo (D2 de MDA-6).
            if ticket.respuesta.respondido_en <= ticket.vence_en:
                a_tiempo += 1
            else:
                tarde += 1
            horas_de_respuesta.append((ticket.respuesta.respondido_en - ticket.creado_en) / timedelta(hours=1))
        elif ticket.vencido:
            vencidos_sin_respuesta += 1
        # Un ticket sin respuesta que sigue en plazo todavía no cumplió ni incumplió (D1 de MDA-7).
    medidos = a_tiempo + tarde + vencidos_sin_respuesta
    return {
        "a_tiempo": a_tiempo,
        "tarde": tarde,
        "vencidos_sin_respuesta": vencidos_sin_respuesta,
        # D1 de MDA-7: un decimal; sin tickets medidos, null.
        "cumplimiento_porcentaje": round(a_tiempo / medidos * 100, 1) if medidos else None,
        # D2 de MDA-7: solo los respondidos, un decimal; sin respondidos, null.
        "promedio_horas_respuesta": (
            round(sum(horas_de_respuesta) / len(horas_de_respuesta), 1) if horas_de_respuesta else None
        ),
    }


def _carga(tickets: list[Ticket]) -> dict:
    # "Vencidos" usa la marca de MDA-6 (D10 de MDA-7).
    return {"abiertos": len(tickets), "vencidos": sum(1 for ticket in tickets if ticket.vencido)}


def _inicio_del_dia(dia: date) -> datetime:
    return datetime.combine(dia, time.min, tzinfo=timezone.utc)
