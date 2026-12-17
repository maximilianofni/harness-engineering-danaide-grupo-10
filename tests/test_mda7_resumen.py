"""MDA-7 T1 — Base, permisos y resumen.

R1. Operaciones recibe el reporte calculado con los datos del momento.
R2. Soporte no puede ver los reportes.
R4. Sin fechas, el reporte considera todos los tickets.
R6. El resumen devuelve total, abiertos y cerrados.
D11 (MDA-7): rutas bajo /reportes, solo operaciones; soporte → 403.
"""


def _crear(cliente, titulo="Sin acceso") -> str:
    return cliente.post("/tickets", json={"prioridad": "media", "titulo": titulo}).json()["id"]


def _cerrar(cliente, ticket_id: str) -> None:
    cliente.post(f"/tickets/{ticket_id}/asignacion", json={"responsable": "ana"})
    cliente.post(f"/tickets/{ticket_id}/respuesta", json={"contenido": "Listo"})
    assert cliente.post(f"/tickets/{ticket_id}/cierre", json={"motivo": "resuelto"}).status_code == 200


def _resumen(cliente) -> dict:
    respuesta = cliente.get("/reportes/resumen")
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


def _rutas_de_reportes(cliente) -> list[str]:
    return [ruta for ruta in cliente.app.openapi()["paths"] if ruta.startswith("/reportes")]


def test_r6_resumen_cuenta_total_abiertos_y_cerrados(cliente):
    _crear(cliente)
    _crear(cliente)
    _cerrar(cliente, _crear(cliente))

    resumen = _resumen(cliente)

    assert (resumen["total"], resumen["abiertos"], resumen["cerrados"]) == (3, 2, 1)


def test_r6_resumen_sin_tickets_da_ceros(cliente):
    resumen = _resumen(cliente)

    assert (resumen["total"], resumen["abiertos"], resumen["cerrados"]) == (0, 0, 0)


def test_r4_sin_fechas_cuenta_todos_los_tickets(cliente, base_sqlite_temporal):
    # D5 de MDA-7: sin período, un ticket anterior a MDA-4 también cuenta.
    from uuid import uuid4

    from sqlalchemy import insert

    from mesa_de_ayuda.repository import crear_engine, tickets

    _crear(cliente)
    with crear_engine(base_sqlite_temporal).begin() as conn:
        conn.execute(insert(tickets).values(id=uuid4(), titulo="Ticket viejo", descripcion=None))

    assert _resumen(cliente)["total"] == 2


def test_r1_reporte_refleja_los_datos_del_momento(cliente):
    ticket_id = _crear(cliente)
    assert _resumen(cliente)["abiertos"] == 1

    _cerrar(cliente, ticket_id)

    assert (_resumen(cliente)["abiertos"], _resumen(cliente)["cerrados"]) == (0, 1)


def test_r1_operaciones_ve_los_reportes(cliente):
    rutas = _rutas_de_reportes(cliente)

    assert rutas
    for ruta in rutas:
        assert cliente.get(ruta).status_code == 200, ruta


def test_r2_soporte_no_ve_los_reportes_403(cliente_soporte):
    rutas = _rutas_de_reportes(cliente_soporte)

    assert rutas
    for ruta in rutas:
        respuesta = cliente_soporte.get(ruta)
        assert respuesta.status_code == 403, ruta
        assert respuesta.json() == {"detail": "Tu rol no permite esta operación"}
