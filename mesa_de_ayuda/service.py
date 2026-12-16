"""Reglas de negocio de tickets."""

from collections.abc import Callable
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

from mesa_de_ayuda.config import PLAZOS_DEL_SPEC
from mesa_de_ayuda.repository import (
    CierreDuplicado,
    EscalamientoDuplicado,
    RespuestaDuplicada,
    SqlTicketRepository,
)
from mesa_de_ayuda.schemas import Ticket, TicketCreate

# MDA-5. Todo ticket empieza en nivel 1 (R1 de MDA-5).
NIVEL_INICIAL = 1
# MDA-5. Niveles 1, 2 y 3 (spec de MDA-5).
NIVEL_MAXIMO = 3
# MDA-6. Motivo fijo del escalamiento automático (D11 de MDA-6).
MOTIVO_SLA_VENCIDO = "SLA vencido"


class ErrorDeNegocio(Exception):
    """Rechazo de una operación. Ningún rechazo modifica el ticket (D5 de MDA-2)."""

    status_code = 400


class TicketNoEncontrado(ErrorDeNegocio):
    status_code = 404

    def __init__(self) -> None:
        super().__init__("Ticket no encontrado")


class RespuestaNoEncontrada(ErrorDeNegocio):
    status_code = 404

    def __init__(self) -> None:
        super().__init__("El ticket no tiene respuesta")


class CredencialesInvalidas(ErrorDeNegocio):
    """Inicio de sesión rechazado. El mensaje no dice qué dato falló (R2 de MDA-4b)."""

    status_code = 401

    def __init__(self) -> None:
        super().__init__("Usuario o contraseña incorrectos")


class SesionInvalida(ErrorDeNegocio):
    """Sin sesión, sesión inválida, vencida o de un usuario desactivado (R3 y R4 de MDA-4b)."""

    status_code = 401

    def __init__(self) -> None:
        super().__init__("Sesión inválida o vencida: iniciá sesión")


class PermisoDenegado(ErrorDeNegocio):
    """El rol de la sesión no permite la operación (R6 de MDA-4b)."""

    status_code = 403

    def __init__(self) -> None:
        super().__init__("Tu rol no permite esta operación")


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
        motivos_cierre: tuple[str, ...] = (),
        plazos_por_defecto: dict[str, int] | None = None,
        reloj_vencimientos: Callable[[], datetime] | None = None,
    ) -> None:
        self._repository = repository
        self._responsables = responsables
        self._reloj = reloj
        self._motivos_cierre = motivos_cierre
        self._plazos_por_defecto = dict(plazos_por_defecto or PLAZOS_DEL_SPEC)
        # Hora actual para la marca de vencido y el revisor (D8 de MDA-6).
        self._reloj_vencimientos = reloj_vencimientos or _ahora_utc

    def create(self, data: TicketCreate) -> Ticket:
        ticket_id = uuid4()
        creado_en = self._reloj()
        self._repository.add(
            ticket_id, data.titulo, data.descripcion, data.prioridad, creado_en, self._vencimiento(creado_en, data.prioridad)
        )
        return self._buscar(ticket_id)

    def list(self, vencido: bool | None = None) -> list[Ticket]:
        ahora = self._reloj_vencimientos()
        # El repositorio devuelve los tickets en orden de creación (D7 de MDA-1).
        tickets = [_a_ticket(fila, ahora) for fila in self._repository.list()]
        # Primero los vencidos sin respuesta, del más atrasado al menos atrasado. El orden
        # es estable: con el mismo vencimiento, y entre los demás, sigue el de creación (D9 de MDA-6).
        tickets.sort(key=_orden_del_listado)
        # Filtro opcional por la marca de vencido (D10 de MDA-6).
        if vencido is not None:
            tickets = [ticket for ticket in tickets if ticket.vencido == vencido]
        return tickets

    def get(self, raw_id: str) -> Ticket | None:
        ticket_id = _parsear_id(raw_id)
        return self._buscar(ticket_id) if ticket_id else None

    def asignar(self, raw_id: str, responsable: str) -> Ticket:
        ticket = self._existente(raw_id)
        # Solo responsables de la lista conocida, comparados exacto (D1 y D2 de MDA-2).
        if responsable not in self._responsables:
            raise DatosInvalidos("El responsable no está en la lista de responsables conocidos")
        # Se reasigna solo mientras no haya respuesta (decisión del 2026-12-11).
        if ticket.respuesta is not None:
            raise OperacionNoPermitida("El ticket ya tiene respuesta: no se puede reasignar")
        self._repository.add_asignacion(ticket.id, responsable, self._reloj())
        return self._buscar(ticket.id)

    def responder(self, raw_id: str, contenido: str) -> Ticket:
        ticket = self._existente(raw_id)
        # Primero se asigna y después se responde (decisión del 2026-12-11).
        if ticket.responsable is None:
            raise OperacionNoPermitida("El ticket no tiene responsable: primero hay que asignarlo")
        # Un ticket admite una sola respuesta (decisión del 2026-12-11).
        if ticket.respuesta is not None:
            raise OperacionNoPermitida("El ticket ya tiene respuesta")
        try:
            self._repository.add_respuesta(ticket.id, contenido, self._reloj())
        except RespuestaDuplicada:
            # Otro pedido respondió entre el control de arriba y el guardado (D10 de MDA-2).
            raise OperacionNoPermitida("El ticket ya tiene respuesta") from None
        return self._buscar(ticket.id)

    def editar_respuesta(self, raw_id: str, contenido: str) -> Ticket:
        ticket = self._existente(raw_id)
        # Sin respuesta no hay nada que editar (D7 de MDA-2).
        if ticket.respuesta is None:
            raise RespuestaNoEncontrada()
        # La respuesta se edita hasta que el ticket se cierra (R7 de MDA-3).
        if ticket.estado == "cerrado":
            raise OperacionNoPermitida("El ticket está cerrado: no se puede editar la respuesta")
        self._repository.update_respuesta(ticket.id, contenido, self._reloj())
        return self._buscar(ticket.id)

    def cerrar(self, raw_id: str, motivo: str, comentario: str | None) -> Ticket:
        ticket = self._existente(raw_id)
        # Orden de controles: existencia, datos, estado (D6 de MDA-3).
        # Solo motivos de la lista, comparados exacto (D1 y D2 de MDA-3).
        if motivo not in self._motivos_cierre:
            raise DatosInvalidos("El motivo no está en la lista de motivos de cierre")
        # Un ticket cerrado no se cierra de nuevo ni se reabre (decisión del 2026-12-15).
        if ticket.estado == "cerrado":
            raise OperacionNoPermitida("El ticket ya está cerrado")
        # Solo se cierra un ticket respondido (decisión del 2026-12-15).
        if ticket.respuesta is None:
            raise OperacionNoPermitida("El ticket no tiene respuesta: no se puede cerrar")
        try:
            self._repository.add_cierre(ticket.id, motivo, comentario, self._reloj())
        except CierreDuplicado:
            # Otro pedido cerró entre el control de arriba y el guardado (D8 de MDA-3).
            raise OperacionNoPermitida("El ticket ya está cerrado") from None
        return self._buscar(ticket.id)

    def cambiar_prioridad(self, raw_id: str, prioridad: str) -> Ticket:
        ticket = self._existente(raw_id)
        # La prioridad se cambia solo mientras no haya respuesta (decisión del 2026-12-16).
        if ticket.respuesta is not None:
            raise OperacionNoPermitida("El ticket ya tiene respuesta: no se puede cambiar la prioridad")
        # Sin fecha de creación no hay desde dónde calcular el vencimiento (D8 de MDA-4).
        if ticket.creado_en is None:
            raise OperacionNoPermitida("El ticket es anterior a MDA-4: no tiene fecha de creación")
        # El vencimiento se recalcula desde la creación con el plazo vigente (R4 de MDA-4).
        self._repository.update_prioridad(ticket.id, prioridad, self._vencimiento(ticket.creado_en, prioridad))
        return self._buscar(ticket.id)

    def escalar(self, raw_id: str, nivel: int, motivo: str, usuario: str | None) -> Ticket:
        ticket = self._existente(raw_id)
        # Orden de controles: existencia, datos, respuesta, nivel (D5 de MDA-5).
        # Se escala solo mientras no haya respuesta; un ticket cerrado siempre la tiene
        # (decisión del 2026-12-16, R5 de MDA-5).
        if ticket.respuesta is not None:
            raise OperacionNoPermitida("El ticket ya tiene respuesta: no se puede cambiar el nivel")
        # Se sube o se baja de a un nivel; tampoco se "escala" al mismo nivel (R4 y D3 de MDA-5).
        if abs(nivel - ticket.nivel) != 1:
            raise OperacionNoPermitida(
                f"El ticket está en nivel {ticket.nivel}: solo puede pasar al nivel inmediato superior o inferior"
            )
        # El historial guarda el escalamiento con el usuario de la sesión (R3 y D8 de MDA-5).
        try:
            self._repository.add_escalamiento(
                ticket.id, len(ticket.escalamientos) + 1, ticket.nivel, nivel, motivo, self._reloj(), usuario
            )
        except EscalamientoDuplicado:
            # Otro pedido escaló entre el control de arriba y el guardado (D7 de MDA-5).
            raise OperacionNoPermitida("Otro pedido cambió el nivel del ticket: volvé a consultarlo") from None
        return self._buscar(ticket.id)

    def revisar_vencidos(self) -> int:
        """Sube un nivel a cada ticket vencido sin respuesta (R4 de MDA-6). Devuelve cuántos escaló."""
        # Una sola hora para toda la revisión: decide la marca y es la hora del escalamiento (D8 de MDA-6).
        ahora = self._reloj_vencimientos()
        escalados = 0
        for fila in self._repository.list():
            ticket = _a_ticket(fila, ahora)
            # En nivel 3 solo queda la marca: no hay nivel 4 (R7 de MDA-6).
            if not ticket.vencido or ticket.respuesta is not None or ticket.nivel >= NIVEL_MAXIMO:
                continue
            # Una sola vez: un escalamiento sin usuario es uno automático (R6 y D4 de MDA-6).
            if any(escalamiento.usuario is None for escalamiento in ticket.escalamientos):
                continue
            try:
                # Sin usuario: lo escala el sistema (R5 de MDA-6, D8 de MDA-5).
                self._repository.add_escalamiento(
                    ticket.id,
                    len(ticket.escalamientos) + 1,
                    ticket.nivel,
                    ticket.nivel + 1,
                    MOTIVO_SLA_VENCIDO,
                    ahora,
                    None,
                )
            except EscalamientoDuplicado:
                # Una persona lo escaló al mismo tiempo: la revisión siguiente lo vuelve a evaluar (D7 de MDA-6).
                continue
            escalados += 1
        return escalados

    def modificar_plazo(self, prioridad: str, horas: int) -> dict[str, int]:
        # Los vencimientos ya calculados no cambian: se guardan en cada ticket (R12 y D4 de MDA-4).
        self._repository.set_plazo(prioridad, horas)
        return self.plazos()

    def plazos(self) -> dict[str, int]:
        # Plazo vigente: el modificado en la configuración o, si no hay, el por defecto (D3 de MDA-4).
        return {**self._plazos_por_defecto, **self._repository.get_plazos()}

    def _vencimiento(self, creado_en: datetime, prioridad: str) -> datetime:
        # Creación más el plazo vigente de la prioridad, en horas corridas (R3 de MDA-4).
        return creado_en + timedelta(hours=self.plazos()[prioridad])

    def _existente(self, raw_id: str) -> Ticket:
        ticket = self.get(raw_id)
        if ticket is None:
            raise TicketNoEncontrado()
        return ticket

    def _buscar(self, ticket_id: UUID) -> Ticket | None:
        fila = self._repository.get(ticket_id)
        return _a_ticket(fila, self._reloj_vencimientos()) if fila else None


def _ahora_utc() -> datetime:
    return datetime.now(timezone.utc)


def _parsear_id(raw_id: str) -> UUID | None:
    # Un ID con formato inválido no existe: se responde igual que un ID inexistente (D4 de MDA-1).
    try:
        return UUID(raw_id)
    except ValueError:
        return None


def _a_ticket(fila: dict, ahora: datetime) -> Ticket:
    historial = fila["asignaciones"]
    # El responsable actual es el de la última asignación (D4 de MDA-2).
    responsable = historial[-1]["responsable"] if historial else None
    # Un ticket está cerrado si tiene un cierre registrado (D4 de MDA-3).
    estado = "cerrado" if fila["cierre"] else "abierto"
    # El nivel actual es el nuevo del último escalamiento; sin escalamientos es 1 (D1 de MDA-5).
    escalamientos = fila["escalamientos"]
    nivel = escalamientos[-1]["nivel_nuevo"] if escalamientos else NIVEL_INICIAL
    return Ticket(**fila, responsable=responsable, estado=estado, nivel=nivel, vencido=_esta_vencido(fila, ahora))


def _esta_vencido(fila: dict, ahora: datetime) -> bool:
    """Marca de vencido, deducida al consultar (D1 de MDA-6)."""
    vence_en = fila.get("vence_en")
    # Un ticket anterior a MDA-4 no tiene vencimiento: nunca vence (D3 de MDA-6).
    if vence_en is None:
        return False
    # Respondido tarde, la marca queda; a tiempo, no la tiene (R2 y R3 de MDA-6).
    # Justo en la hora del vencimiento es a tiempo (D2 de MDA-6).
    if fila["respuesta"] is not None:
        return fila["respuesta"]["respondido_en"] > vence_en
    return ahora > vence_en


def _orden_del_listado(ticket: Ticket) -> tuple:
    # Los vencidos sin respuesta van primero, ordenados por vencimiento (R11 de MDA-6).
    if ticket.vencido and ticket.respuesta is None:
        return (0, ticket.vence_en)
    return (1,)
