"""Fábrica de la aplicación FastAPI."""

from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from mesa_de_ayuda.config import load_settings
from mesa_de_ayuda.reportes import ReporteService
from mesa_de_ayuda.repository import SqlTicketRepository, SqlUsuarioRepository, crear_engine
from mesa_de_ayuda.revisor import RevisorDeVencimientos
from mesa_de_ayuda.routes import router
from mesa_de_ayuda.routes_reportes import router as router_reportes
from mesa_de_ayuda.routes_usuarios import router as router_usuarios
from mesa_de_ayuda.routes_usuarios import router_gestion as router_gestion_usuarios
from mesa_de_ayuda.service import ErrorDeNegocio, TicketService
from mesa_de_ayuda.usuarios import UsuarioService


def reloj_utc() -> datetime:
    return datetime.now(timezone.utc)


def create_app(
    reloj: Callable[[], datetime] = reloj_utc,
    reloj_sesiones: Callable[[], datetime] = reloj_utc,
    reloj_vencimientos: Callable[[], datetime] = reloj_utc,
    intervalo_revision: timedelta | None = None,
) -> FastAPI:
    # Los relojes se pueden reemplazar en los tests (D3 de MDA-2, D8 de MDA-4b y D8 de MDA-6).
    settings = load_settings()
    engine = crear_engine(settings.database_url)
    usuario_service = UsuarioService(SqlUsuarioRepository(engine), settings.horas_sesion, reloj_sesiones)
    usuario_service.asegurar_primer_usuario(settings.admin_usuario, settings.admin_contrasena)

    ticket_service = TicketService(
        SqlTicketRepository(engine),
        responsables=settings.responsables,
        reloj=reloj,
        motivos_cierre=settings.motivos_cierre,
        plazos_por_defecto=settings.plazos_por_defecto,
        reloj_vencimientos=reloj_vencimientos,
    )
    # Revisa los vencidos cada N minutos de la configuración, o el intervalo de los tests (D5 de MDA-6).
    revisor = RevisorDeVencimientos(
        ticket_service.revisar_vencidos, intervalo_revision or timedelta(minutes=settings.minutos_revision_sla)
    )

    @asynccontextmanager
    async def ciclo_de_vida(app: FastAPI) -> AsyncIterator[None]:
        # El revisor arranca y termina con la aplicación (D5 de MDA-6).
        revisor.iniciar()
        try:
            yield
        finally:
            revisor.detener()

    app = FastAPI(title="Mesa de Ayuda", lifespan=ciclo_de_vida)
    app.state.usuario_service = usuario_service
    app.state.ticket_service = ticket_service
    app.state.revisor = revisor
    app.state.reporte_service = ReporteService(
        ticket_service, motivos_cierre=settings.motivos_cierre, responsables=settings.responsables
    )
    app.include_router(router)
    app.include_router(router_usuarios)
    app.include_router(router_gestion_usuarios)
    app.include_router(router_reportes)
    app.add_exception_handler(ErrorDeNegocio, _responder_error_de_negocio)
    return app


def _responder_error_de_negocio(request: Request, error: ErrorDeNegocio) -> JSONResponse:
    # 401 indica cómo autenticarse, según el estándar HTTP.
    headers = {"WWW-Authenticate": "Bearer"} if error.status_code == 401 else None
    return JSONResponse(status_code=error.status_code, content={"detail": str(error)}, headers=headers)
