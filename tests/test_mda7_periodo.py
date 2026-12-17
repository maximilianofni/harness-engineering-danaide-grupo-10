"""MDA-7 T2 — Período.

R3. Con fecha desde, hasta o ambas, el reporte considera solo los tickets creados en ese período.
R5. Una fecha inválida o desde posterior a hasta se rechaza.
D3 (MDA-7): por día de creación en UTC, AAAA-MM-DD, ambas fechas inclusivas.
D4 (MDA-7): rechazos → 422. D5: con período, los tickets sin fecha de creación quedan afuera.

Los tests usan el resumen; los demás reportes comparten el mismo filtro y lo comprueban en sus tareas.
"""

from datetime import datetime, timezone

import pytest


def _crear_en(cliente, reloj, momento: datetime, titulo: str) -> None:
    reloj.siguiente = momento
    cliente.post("/tickets", json={"prioridad": "media", "titulo": titulo})


def _crear_cuatro_dias(cliente, reloj) -> None:
    _crear_en(cliente, reloj, datetime(2026, 12, 14, 23, 59, tzinfo=timezone.utc), "14 tarde")
    _crear_en(cliente, reloj, datetime(2026, 12, 15, 0, 0, tzinfo=timezone.utc), "15 temprano")
    _crear_en(cliente, reloj, datetime(2026, 12, 15, 23, 59, tzinfo=timezone.utc), "15 tarde")
    _crear_en(cliente, reloj, datetime(2026, 12, 16, 0, 0, tzinfo=timezone.utc), "16 temprano")


def _total(cliente, consulta: str) -> int:
    respuesta = cliente.get(f"/reportes/resumen{consulta}")
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()["total"]


def test_r3_desde_y_hasta_filtran_por_dia_de_creacion(cliente, reloj):
    _crear_cuatro_dias(cliente, reloj)

    # Los dos bordes son inclusivos: todo el 15, de 00:00 a 23:59.
    assert _total(cliente, "?desde=2026-12-15&hasta=2026-12-15") == 2
    assert _total(cliente, "?desde=2026-12-14&hasta=2026-12-16") == 4


def test_r3_solo_desde(cliente, reloj):
    _crear_cuatro_dias(cliente, reloj)

    assert _total(cliente, "?desde=2026-12-15") == 3


def test_r3_solo_hasta(cliente, reloj):
    _crear_cuatro_dias(cliente, reloj)

    assert _total(cliente, "?hasta=2026-12-15") == 3


def test_r3_con_periodo_excluye_tickets_sin_fecha_de_creacion(cliente, reloj, base_sqlite_temporal):
    from uuid import uuid4

    from sqlalchemy import insert

    from mesa_de_ayuda.repository import crear_engine, tickets

    _crear_cuatro_dias(cliente, reloj)
    with crear_engine(base_sqlite_temporal).begin() as conn:
        conn.execute(insert(tickets).values(id=uuid4(), titulo="Ticket viejo", descripcion=None))

    assert _total(cliente, "") == 5
    assert _total(cliente, "?desde=2000-01-01") == 4
    assert _total(cliente, "?hasta=2100-01-01") == 4


def test_r3_la_respuesta_repite_el_periodo(cliente):
    assert cliente.get("/reportes/resumen?desde=2026-12-01").json()["periodo"] == {
        "desde": "2026-12-01",
        "hasta": None,
    }
    assert cliente.get("/reportes/resumen").json()["periodo"] == {"desde": None, "hasta": None}


@pytest.mark.parametrize("fecha", ["2026-13-01", "ayer", "01/12/2026", "2026-02-30"])
def test_r5_fecha_invalida_devuelve_422(cliente, fecha):
    assert cliente.get(f"/reportes/resumen?desde={fecha}").status_code == 422
    assert cliente.get(f"/reportes/resumen?hasta={fecha}").status_code == 422


def test_r5_desde_posterior_a_hasta_devuelve_422(cliente):
    respuesta = cliente.get("/reportes/resumen?desde=2026-12-16&hasta=2026-12-15")

    assert respuesta.status_code == 422
    assert respuesta.json() == {"detail": "La fecha desde no puede ser posterior a la fecha hasta"}
