"""Fábrica de la aplicación FastAPI."""

from collections.abc import Callable
from datetime import datetime, timezone

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from mesa_de_ayuda.config import load_settings
from mesa_de_ayuda.repository import SqlTicketRepository, crear_engine
from mesa_de_ayuda.routes import router
from mesa_de_ayuda.service import ErrorDeNegocio, TicketService


def reloj_utc() -> datetime:
    return datetime.now(timezone.utc)


def create_app(reloj: Callable[[], datetime] = reloj_utc) -> FastAPI:
    # El reloj se puede reemplazar en los tests (D3 de MDA-2).
    settings = load_settings()
    app = FastAPI(title="Mesa de Ayuda")
    app.state.ticket_service = TicketService(
        SqlTicketRepository(crear_engine(settings.database_url)),
        responsables=settings.responsables,
        reloj=reloj,
        motivos_cierre=settings.motivos_cierre,
        plazos_por_defecto=settings.plazos_por_defecto,
    )
    app.include_router(router)
    app.add_exception_handler(ErrorDeNegocio, _responder_error_de_negocio)
    return app


def _responder_error_de_negocio(request: Request, error: ErrorDeNegocio) -> JSONResponse:
    return JSONResponse(status_code=error.status_code, content={"detail": str(error)})
