"""R4 — Mientras un ticket de soporte esté creado, el sistema deberá conservarlo
de modo que una consulta que lo alcance pueda devolverlo.

Alcance de MDA-1 (D1, desde T9): conservar en la base de datos, también después de un reinicio.
"""

from fastapi.testclient import TestClient

from conftest import con_sesion

from mesa_de_ayuda.app import create_app


def _client() -> TestClient:
    return con_sesion(create_app())


def test_r4_ticket_creado_se_puede_consultar_despues():
    client = _client()
    creado = client.post("/tickets", json={"prioridad": "media", "titulo": "Correo caído"}).json()

    # Consulta posterior, en otra request.
    response = client.get(f"/tickets/{creado['id']}")

    assert response.status_code == 200
    assert response.json() == creado


def test_r4_ticket_creado_aparece_en_listado():
    client = _client()
    creado = client.post("/tickets", json={"prioridad": "media", "titulo": "VPN lenta"}).json()

    response = client.get("/tickets")

    assert response.status_code == 200
    assert creado["id"] in [ticket["id"] for ticket in response.json()]


def test_r4_ticket_creado_sigue_disponible_despues_de_reiniciar():
    # D1 (T9): la conservación sobrevive al reinicio del proceso. Dos apps con la
    # misma base simulan un reinicio.
    antes = con_sesion(create_app())
    creado = antes.post("/tickets", json={"prioridad": "media", "titulo": "Monitor sin señal"}).json()

    despues = con_sesion(create_app())
    response = despues.get(f"/tickets/{creado['id']}")

    assert response.status_code == 200
    assert response.json() == creado
    assert [t["id"] for t in despues.get("/tickets").json()] == [creado["id"]]
