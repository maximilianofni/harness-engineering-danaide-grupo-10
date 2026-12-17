"""MDA-7 T6 — Carga por responsable.

R13. Por responsable: tickets abiertos asignados y cuántos de ellos están vencidos.
D10 (MDA-7): solo abiertos, por responsable actual; todos los responsables de la configuración,
con 0 si no tienen tickets, y después los que tienen tickets pero ya no están en la lista;
los abiertos sin responsable van aparte. "Vencidos" usa la marca de MDA-6.

Responsables de los tests: ana, bruno, carla. Plazos: crítica 4 h, baja 72 h.
"""

from datetime import datetime, timezone


def _crear(cliente, prioridad="baja") -> str:
    return cliente.post("/tickets", json={"prioridad": prioridad, "titulo": "Sin acceso"}).json()["id"]


def _asignar(cliente, ticket_id: str, responsable: str) -> None:
    assert cliente.post(f"/tickets/{ticket_id}/asignacion", json={"responsable": responsable}).status_code == 200


def _carga(cliente, consulta: str = "") -> dict:
    respuesta = cliente.get(f"/reportes/carga-por-responsable{consulta}")
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


def test_r13_cuenta_abiertos_y_vencidos_por_responsable(cliente, reloj_vencimientos):
    _asignar(cliente, _crear(cliente, "critica"), "ana")
    _asignar(cliente, _crear(cliente, "baja"), "ana")
    reasignado = _crear(cliente, "baja")
    _asignar(cliente, reasignado, "ana")
    _asignar(cliente, reasignado, "bruno")

    reloj_vencimientos.avanzar(hours=5)

    assert _carga(cliente)["responsables"] == {
        "ana": {"abiertos": 2, "vencidos": 1},
        "bruno": {"abiertos": 1, "vencidos": 0},
        "carla": {"abiertos": 0, "vencidos": 0},
    }


def test_r13_no_cuenta_cerrados(cliente):
    ticket_id = _crear(cliente)
    _asignar(cliente, ticket_id, "ana")
    cliente.post(f"/tickets/{ticket_id}/respuesta", json={"contenido": "Listo"})
    cliente.post(f"/tickets/{ticket_id}/cierre", json={"motivo": "resuelto"})

    assert _carga(cliente)["responsables"]["ana"] == {"abiertos": 0, "vencidos": 0}


def test_r13_responsables_sin_tickets_aparecen_con_0(cliente):
    carga = _carga(cliente)

    assert carga["responsables"] == {nombre: {"abiertos": 0, "vencidos": 0} for nombre in ("ana", "bruno", "carla")}
    assert carga["sin_responsable"] == {"abiertos": 0, "vencidos": 0}


def test_r13_responsable_quitado_de_la_configuracion_sigue_apareciendo(
    cliente, monkeypatch, reloj, reloj_sesiones, reloj_vencimientos
):
    from conftest import con_sesion

    from mesa_de_ayuda.app import create_app

    _asignar(cliente, _crear(cliente), "carla")
    _asignar(cliente, _crear(cliente), "bruno")
    monkeypatch.setenv("MESA_DE_AYUDA_RESPONSABLES", "ana,diego")
    reiniciado = con_sesion(
        create_app(reloj=reloj, reloj_sesiones=reloj_sesiones, reloj_vencimientos=reloj_vencimientos)
    )

    assert list(_carga(reiniciado)["responsables"].items()) == [
        ("ana", {"abiertos": 0, "vencidos": 0}),
        ("diego", {"abiertos": 0, "vencidos": 0}),
        ("bruno", {"abiertos": 1, "vencidos": 0}),
        ("carla", {"abiertos": 1, "vencidos": 0}),
    ]


def test_r13_tickets_sin_responsable_van_aparte(cliente, reloj_vencimientos):
    _crear(cliente, "critica")
    _crear(cliente, "baja")

    reloj_vencimientos.avanzar(hours=5)

    carga = _carga(cliente)
    assert carga["sin_responsable"] == {"abiertos": 2, "vencidos": 1}
    assert "sin_responsable" not in carga["responsables"]


def test_r13_respeta_el_periodo(cliente, reloj):
    reloj.siguiente = datetime(2026, 12, 14, 10, 0, tzinfo=timezone.utc)
    _asignar(cliente, _crear(cliente), "ana")
    reloj.siguiente = datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc)
    _asignar(cliente, _crear(cliente), "bruno")

    responsables = _carga(cliente, "?hasta=2026-12-14")["responsables"]

    assert (responsables["ana"]["abiertos"], responsables["bruno"]["abiertos"]) == (1, 0)
