"""Fábrica de la aplicación FastAPI."""

from fastapi import FastAPI

from mesa_de_ayuda.config import load_settings
from mesa_de_ayuda.repository import SqlTicketRepository, crear_engine
from mesa_de_ayuda.routes import router
from mesa_de_ayuda.service import TicketService


def create_app() -> FastAPI:
    settings = load_settings()
    app = FastAPI(title="Mesa de Ayuda")
    app.state.ticket_service = TicketService(SqlTicketRepository(crear_engine(settings.database_url)))
    app.include_router(router)
    return app
