"""Rutas HTTP de reportes (MDA-7)."""

from fastapi import APIRouter, Depends, Request

from mesa_de_ayuda.permisos import solo_operaciones
from mesa_de_ayuda.reportes import ReporteService

# Los reportes son solo de operaciones (R2 y D11 de MDA-7).
router = APIRouter(prefix="/reportes", dependencies=[Depends(solo_operaciones)])


def get_reporte_service(request: Request) -> ReporteService:
    return request.app.state.reporte_service


@router.get("/resumen")
def resumen(request: Request) -> dict:
    return get_reporte_service(request).resumen()
