"""MDA-4 T1 — Base: plazos por defecto y consulta de plazos.

D2 (MDA-4): los plazos por defecto entran por MESA_DE_AYUDA_PLAZOS_POR_DEFECTO.
Sin la variable se usan los del spec (R8).
R8. Plazos por defecto: crítica 4 h, alta 8 h, media 24 h y baja 72 h.
R9. Consultar los plazos vigentes de cada prioridad.
"""

import pytest

from mesa_de_ayuda.config import load_settings

PLAZOS_DEL_SPEC = {"critica": 4, "alta": 8, "media": 24, "baja": 72}


def test_config_lee_los_plazos_del_entorno(monkeypatch):
    monkeypatch.setenv("MESA_DE_AYUDA_PLAZOS_POR_DEFECTO", "critica=2, alta=6")

    assert load_settings().plazos_por_defecto == {"critica": 2, "alta": 6, "media": 24, "baja": 72}


def test_config_sin_plazos_usa_los_del_spec(monkeypatch):
    monkeypatch.delenv("MESA_DE_AYUDA_PLAZOS_POR_DEFECTO", raising=False)

    assert load_settings().plazos_por_defecto == PLAZOS_DEL_SPEC


@pytest.mark.parametrize("valor", ["urgente=3", "alta=0", "alta=-1", "alta=dos", "alta"])
def test_config_rechaza_plazos_invalidos(monkeypatch, valor):
    monkeypatch.setenv("MESA_DE_AYUDA_PLAZOS_POR_DEFECTO", valor)

    with pytest.raises(ValueError):
        load_settings()


def test_r8_plazos_por_defecto(cliente):
    response = cliente.get("/configuracion/plazos")

    assert response.status_code == 200
    assert response.json() == PLAZOS_DEL_SPEC


def test_r9_consultar_plazos_devuelve_cada_prioridad(monkeypatch, reloj, reloj_vencimientos):
    from conftest import con_sesion

    from mesa_de_ayuda.app import create_app

    monkeypatch.setenv("MESA_DE_AYUDA_PLAZOS_POR_DEFECTO", "critica=1,alta=2,media=3,baja=5")
    cliente = con_sesion(create_app(reloj=reloj, reloj_vencimientos=reloj_vencimientos))

    assert cliente.get("/configuracion/plazos").json() == {"critica": 1, "alta": 2, "media": 3, "baja": 5}
