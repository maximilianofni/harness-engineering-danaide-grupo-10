"""Rutas HTTP de tickets."""

from fastapi import APIRouter, Depends, HTTPException, Request, status

from mesa_de_ayuda.permisos import solo_operaciones, usuario_actual

from mesa_de_ayuda.schemas import (
    AsignacionCreate,
    CierreCreate,
    EscalamientoCreate,
    PlazoUpdate,
    Prioridad,
    PrioridadUpdate,
    RespuestaCreate,
    Ticket,
    TicketCreate,
    UsuarioActual,
)
from mesa_de_ayuda.service import TicketService

# Todas estas rutas exigen una sesión válida (R3 de MDA-4b).
router = APIRouter(dependencies=[Depends(usuario_actual)])


def get_service(request: Request) -> TicketService:
    return request.app.state.ticket_service


@router.post("/tickets", status_code=status.HTTP_201_CREATED, response_model=Ticket)
def crear_ticket(data: TicketCreate, request: Request) -> Ticket:
    return get_service(request).create(data)


@router.get("/tickets", response_model=list[Ticket])
def listar_tickets(request: Request, vencido: bool | None = None) -> list[Ticket]:
    # `?vencido=true` o `?vencido=false` filtra por la marca de vencido (D10 de MDA-6).
    return get_service(request).list(vencido)


@router.get("/tickets/{ticket_id}", response_model=Ticket)
def obtener_ticket(ticket_id: str, request: Request) -> Ticket:
    ticket = get_service(request).get(ticket_id)
    if ticket is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket no encontrado")
    return ticket


@router.post("/tickets/{ticket_id}/asignacion", response_model=Ticket)
def asignar_ticket(ticket_id: str, data: AsignacionCreate, request: Request) -> Ticket:
    return get_service(request).asignar(ticket_id, data.responsable)


@router.post("/tickets/{ticket_id}/respuesta", status_code=status.HTTP_201_CREATED, response_model=Ticket)
def responder_ticket(ticket_id: str, data: RespuestaCreate, request: Request) -> Ticket:
    return get_service(request).responder(ticket_id, data.contenido)


@router.put("/tickets/{ticket_id}/respuesta", response_model=Ticket)
def editar_respuesta(ticket_id: str, data: RespuestaCreate, request: Request) -> Ticket:
    return get_service(request).editar_respuesta(ticket_id, data.contenido)


@router.post("/tickets/{ticket_id}/cierre", response_model=Ticket)
def cerrar_ticket(ticket_id: str, data: CierreCreate, request: Request) -> Ticket:
    return get_service(request).cerrar(ticket_id, data.motivo, data.comentario)


@router.put("/tickets/{ticket_id}/prioridad", response_model=Ticket)
def cambiar_prioridad(ticket_id: str, data: PrioridadUpdate, request: Request) -> Ticket:
    return get_service(request).cambiar_prioridad(ticket_id, data.prioridad)


@router.post("/tickets/{ticket_id}/escalamiento", response_model=Ticket)
def escalar_ticket(
    ticket_id: str,
    data: EscalamientoCreate,
    request: Request,
    usuario: UsuarioActual = Depends(usuario_actual),
) -> Ticket:
    # Soporte y operaciones escalan por igual (decisión del 2026-12-16).
    return get_service(request).escalar(ticket_id, data.nivel, data.motivo, usuario.usuario)


@router.get("/configuracion/plazos")
def consultar_plazos(request: Request) -> dict[str, int]:
    return get_service(request).plazos()


@router.put("/configuracion/plazos/{prioridad}", dependencies=[Depends(solo_operaciones)])
def modificar_plazo(prioridad: Prioridad, data: PlazoUpdate, request: Request) -> dict[str, int]:
    return get_service(request).modificar_plazo(prioridad, data.horas)
