"""MDA-2 T1 — Base: lista de responsables, reloj y formato del ticket.

D1 (MDA-2): la lista de responsables entra por MESA_DE_AYUDA_RESPONSABLES.
R14 y R15, parcial: un ticket nuevo no tiene responsable, historial ni respuesta.
"""

from mesa_de_ayuda.config import load_settings


def test_config_lee_la_lista_de_responsables_del_entorno(monkeypatch):
    monkeypatch.setenv("MESA_DE_AYUDA_RESPONSABLES", "ana, bruno")

    assert load_settings().responsables == ("ana", "bruno")


def test_config_sin_responsables_devuelve_lista_vacia(monkeypatch):
    monkeypatch.delenv("MESA_DE_AYUDA_RESPONSABLES", raising=False)

    assert load_settings().responsables == ()


def test_r14_ticket_nuevo_no_tiene_responsable_ni_historial(cliente):
    creado = cliente.post("/tickets", json={"titulo": "Teclado roto"}).json()

    ticket = cliente.get(f"/tickets/{creado['id']}").json()

    assert ticket["responsable"] is None
    assert ticket["asignaciones"] == []


def test_r15_ticket_nuevo_no_tiene_respuesta(cliente):
    creado = cliente.post("/tickets", json={"titulo": "Teclado roto"}).json()

    ticket = cliente.get(f"/tickets/{creado['id']}").json()

    assert ticket["respuesta"] is None
