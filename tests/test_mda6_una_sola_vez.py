"""MDA-6 T4 — Una sola vez.

R6. Un ticket vencido que ya escaló automáticamente no vuelve a escalar automáticamente,
    aunque una persona lo haya bajado de nivel después.
D4 (MDA-6): "ya escaló automáticamente" = el historial tiene un escalamiento sin usuario.
D7 (MDA-6): un choque con un escalamiento manual simultáneo se saltea sin error.
"""

from mesa_de_ayuda.repository import SqlTicketRepository, crear_engine
from mesa_de_ayuda.schemas import TicketCreate
from mesa_de_ayuda.service import TicketService


def _crear(cliente) -> str:
    return cliente.post("/tickets", json={"prioridad": "critica", "titulo": "Sin acceso"}).json()["id"]


def _escalar(cliente, ticket_id: str, nivel: int) -> None:
    respuesta = cliente.post(f"/tickets/{ticket_id}/escalamiento", json={"nivel": nivel, "motivo": "A mano"})
    assert respuesta.status_code == 200, respuesta.text


def _revisar(cliente) -> int:
    return cliente.app.state.ticket_service.revisar_vencidos()


def _niveles(cliente, ticket_id: str) -> list[tuple[int, int]]:
    historial = cliente.get(f"/tickets/{ticket_id}").json()["escalamientos"]
    return [(e["nivel_anterior"], e["nivel_nuevo"]) for e in historial]


def test_r6_segunda_revision_no_vuelve_a_escalar(cliente, reloj_vencimientos):
    ticket_id = _crear(cliente)
    reloj_vencimientos.avanzar(hours=5)

    assert _revisar(cliente) == 1
    reloj_vencimientos.avanzar(minutes=5)
    assert _revisar(cliente) == 0

    assert _niveles(cliente, ticket_id) == [(1, 2)]


def test_r6_bajado_por_una_persona_no_vuelve_a_subir(cliente, reloj_vencimientos):
    ticket_id = _crear(cliente)
    reloj_vencimientos.avanzar(hours=5)
    _revisar(cliente)
    _escalar(cliente, ticket_id, 1)

    reloj_vencimientos.avanzar(minutes=5)
    _revisar(cliente)

    assert _niveles(cliente, ticket_id) == [(1, 2), (2, 1)]


def test_r6_escalado_a_mano_antes_de_vencer_escala_igual_al_vencer(cliente, reloj_vencimientos):
    ticket_id = _crear(cliente)
    _escalar(cliente, ticket_id, 2)
    _escalar(cliente, ticket_id, 1)

    reloj_vencimientos.avanzar(hours=5)
    _revisar(cliente)

    assert _niveles(cliente, ticket_id) == [(1, 2), (2, 1), (1, 2)]


class _RepositorioConCarrera(SqlTicketRepository):
    """Simula una persona que escala el primer ticket justo antes de que lo guarde la revisión."""

    def __init__(self, engine, ticket_en_carrera) -> None:
        super().__init__(engine)
        self.ticket_en_carrera = ticket_en_carrera

    def add_escalamiento(self, ticket_id, numero, nivel_anterior, nivel_nuevo, motivo, escalado_en, usuario):
        if ticket_id == self.ticket_en_carrera and usuario is None:
            super().add_escalamiento(ticket_id, numero, nivel_anterior, nivel_nuevo, "A mano", escalado_en, "martin")
        super().add_escalamiento(ticket_id, numero, nivel_anterior, nivel_nuevo, motivo, escalado_en, usuario)


def test_r6_choque_con_escalamiento_manual_se_saltea_sin_error(base_sqlite_temporal, reloj, reloj_vencimientos):
    repositorio = _RepositorioConCarrera(crear_engine(base_sqlite_temporal), None)
    servicio = TicketService(repositorio, responsables=(), reloj=reloj, reloj_vencimientos=reloj_vencimientos)
    en_carrera = servicio.create(TicketCreate(titulo="En carrera", prioridad="critica"))
    otro = servicio.create(TicketCreate(titulo="Otro", prioridad="critica"))
    repositorio.ticket_en_carrera = en_carrera.id
    reloj_vencimientos.avanzar(hours=5)

    assert servicio.revisar_vencidos() == 1

    assert [(e.motivo, e.usuario) for e in servicio.get(str(en_carrera.id)).escalamientos] == [("A mano", "martin")]
    assert [(e.motivo, e.usuario) for e in servicio.get(str(otro.id)).escalamientos] == [("SLA vencido", None)]
