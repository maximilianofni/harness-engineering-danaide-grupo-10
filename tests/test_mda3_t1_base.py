"""MDA-3 T1 — Base: lista de motivos de cierre y formato del ticket.

D1 (MDA-3): la lista de motivos entra por MESA_DE_AYUDA_MOTIVOS_CIERRE.
R9, parcial: un ticket nuevo está abierto y no tiene cierre.
"""

from mesa_de_ayuda.config import load_settings


def test_config_lee_la_lista_de_motivos_del_entorno(monkeypatch):
    monkeypatch.setenv("MESA_DE_AYUDA_MOTIVOS_CIERRE", "resuelto, duplicado")

    assert load_settings().motivos_cierre == ("resuelto", "duplicado")


def test_config_sin_motivos_devuelve_lista_vacia(monkeypatch):
    monkeypatch.delenv("MESA_DE_AYUDA_MOTIVOS_CIERRE", raising=False)

    assert load_settings().motivos_cierre == ()


def test_r9_ticket_nuevo_esta_abierto_y_sin_cierre(cliente):
    creado = cliente.post("/tickets", json={"prioridad": "media", "titulo": "Teclado roto"}).json()

    ticket = cliente.get(f"/tickets/{creado['id']}").json()

    assert ticket["estado"] == "abierto"
    assert ticket["cierre"] is None
