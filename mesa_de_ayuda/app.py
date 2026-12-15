"""Fábrica de la aplicación FastAPI."""

from collections.abc import Callable
from datetime import datetime, timezone

from fastapi import FastAPI

from mesa_de_ayuda.config import load_settings
from mesa_de_ayuda.repository import SqlTicketRepository, crear_engine
from mesa_de_ayuda.routes import router
from mesa_de_ayuda.service import TicketService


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
    )
    app.include_router(router)
    return app
