"""Rutas HTTP de reportes (MDA-7)."""

from datetime import date

from fastapi import APIRouter, Depends, Request

from mesa_de_ayuda.permisos import solo_operaciones
from mesa_de_ayuda.reportes import Periodo, ReporteService

# Los reportes son solo de operaciones (R2 y D11 de MDA-7).
router = APIRouter(prefix="/reportes", dependencies=[Depends(solo_operaciones)])


def get_reporte_service(request: Request) -> ReporteService:
    return request.app.state.reporte_service


def periodo(desde: date | None = None, hasta: date | None = None) -> Periodo:
    # Fechas AAAA-MM-DD, opcionales; otro formato → 422 (R3 a R5, D3 y D4 de MDA-7).
    return Periodo(desde, hasta)


@router.get("/resumen")
def resumen(request: Request, periodo: Periodo = Depends(periodo)) -> dict:
    return get_reporte_service(request).resumen(periodo)


@router.get("/sla")
def sla(request: Request, periodo: Periodo = Depends(periodo)) -> dict:
    return get_reporte_service(request).sla(periodo)


@router.get("/motivos-cierre")
def motivos_cierre(request: Request, periodo: Periodo = Depends(periodo)) -> dict:
    return get_reporte_service(request).motivos_cierre(periodo)


@router.get("/escalamientos")
def escalamientos(request: Request, periodo: Periodo = Depends(periodo)) -> dict:
    return get_reporte_service(request).escalamientos(periodo)


@router.get("/carga-por-responsable")
def carga_por_responsable(request: Request, periodo: Periodo = Depends(periodo)) -> dict:
    return get_reporte_service(request).carga_por_responsable(periodo)
