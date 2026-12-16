"""MDA-6 T1 — Base: configuración, reloj y formato del ticket.

D5 (MDA-6): la frecuencia del revisor entra por MESA_DE_AYUDA_MINUTOS_REVISION_SLA, 5 por defecto (R8).
D3 (MDA-6): un ticket anterior a MDA-4 no tiene vencimiento y nunca está vencido.
R10, parcial: un ticket devuelve si está vencido.
"""

import pytest

from mesa_de_ayuda.config import load_settings


def test_config_minutos_de_revision_por_defecto_son_5(monkeypatch):
    monkeypatch.delenv("MESA_DE_AYUDA_MINUTOS_REVISION_SLA", raising=False)

    assert load_settings().minutos_revision_sla == 5


def test_config_lee_minutos_de_revision_del_entorno(monkeypatch):
    monkeypatch.setenv("MESA_DE_AYUDA_MINUTOS_REVISION_SLA", "15")

    assert load_settings().minutos_revision_sla == 15


@pytest.mark.parametrize("valor", ["0", "-1", "cinco", "2.5"])
def test_config_rechaza_minutos_de_revision_invalidos(monkeypatch, valor):
    monkeypatch.setenv("MESA_DE_AYUDA_MINUTOS_REVISION_SLA", valor)

    with pytest.raises(ValueError):
        load_settings()


def test_r10_ticket_nuevo_no_esta_vencido(cliente):
    creado = cliente.post("/tickets", json={"prioridad": "critica", "titulo": "Sin acceso"}).json()

    assert creado["vencido"] is False
    assert cliente.get(f"/tickets/{creado['id']}").json()["vencido"] is False


def test_r10_ticket_anterior_a_mda4_no_esta_vencido(cliente, base_sqlite_temporal, reloj_vencimientos):
    # D3 de MDA-6: un ticket guardado sin SLA, como los creados antes de MDA-4.
    from uuid import uuid4

    from sqlalchemy import insert

    from mesa_de_ayuda.repository import crear_engine, tickets

    ticket_id = uuid4()
    with crear_engine(base_sqlite_temporal).begin() as conn:
        conn.execute(insert(tickets).values(id=ticket_id, titulo="Ticket viejo", descripcion=None))
    reloj_vencimientos.avanzar(days=365)

    assert cliente.get(f"/tickets/{ticket_id}").json()["vencido"] is False
