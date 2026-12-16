"""MDA-5 T5 — Efectos y permisos.

R8. Cambiar el nivel mantiene el responsable, la prioridad y el vencimiento.
R2. Soporte y operaciones escalan por igual (decisión del 2026-12-16). Sin sesión → 401.
"""

from fastapi.testclient import TestClient

from conftest import SOPORTE


def _escalar(cliente, ticket_id: str, nivel: int):
    return cliente.post(f"/tickets/{ticket_id}/escalamiento", json={"nivel": nivel, "motivo": "Requiere acceso"})


def test_r8_escalar_mantiene_responsable_prioridad_y_vencimiento(cliente):
    ticket_id = cliente.post("/tickets", json={"prioridad": "alta", "titulo": "Sin acceso"}).json()["id"]
    cliente.post(f"/tickets/{ticket_id}/asignacion", json={"responsable": "bruno"})
    antes = cliente.get(f"/tickets/{ticket_id}").json()

    despues = _escalar(cliente, ticket_id, 2).json()

    campos = ("responsable", "asignaciones", "prioridad", "creado_en", "vence_en", "estado", "respuesta")
    assert {campo: despues[campo] for campo in campos} == {campo: antes[campo] for campo in campos}


def test_r2_soporte_puede_escalar(cliente, cliente_soporte):
    ticket_id = cliente.post("/tickets", json={"prioridad": "media", "titulo": "Sin acceso"}).json()["id"]

    response = _escalar(cliente_soporte, ticket_id, 2)

    assert response.status_code == 200
    assert response.json()["escalamientos"][0]["usuario"] == SOPORTE


def test_r2_escalar_sin_sesion_devuelve_401_sin_cambios(cliente):
    ticket_id = cliente.post("/tickets", json={"prioridad": "media", "titulo": "Sin acceso"}).json()["id"]
    antes = cliente.get(f"/tickets/{ticket_id}").json()

    response = _escalar(TestClient(cliente.app), ticket_id, 2)

    assert response.status_code == 401
    assert cliente.get(f"/tickets/{ticket_id}").json() == antes
