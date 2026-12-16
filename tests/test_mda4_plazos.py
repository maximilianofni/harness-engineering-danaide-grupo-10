"""MDA-4 — Modificar el plazo de una prioridad.

R10. Modificar el plazo vigente de una prioridad.
R11. Rechazar una prioridad fuera de la lista o un plazo inválido.
R12. Mantener el vencimiento ya calculado de los tickets existentes.

El reloj de prueba da hora(0) a la creación del primer ticket.
"""

from datetime import timedelta

import pytest
from conftest import INICIO, con_sesion
from fastapi.testclient import TestClient

from mesa_de_ayuda.app import create_app


def _iso(momento) -> str:
    return momento.isoformat().replace("+00:00", "Z")


def _modificar(cliente, prioridad: str, horas):
    return cliente.put(f"/configuracion/plazos/{prioridad}", json={"horas": horas})


def _crear(cliente, prioridad: str):
    return cliente.post("/tickets", json={"titulo": "Impresora", "prioridad": prioridad}).json()


# T6 — R10, R11 y R12


def test_r10_modificar_plazo_cambia_el_plazo_vigente(cliente):
    response = _modificar(cliente, "alta", 6)

    assert response.status_code == 200
    assert response.json() == {"critica": 4, "alta": 6, "media": 24, "baja": 72}
    assert cliente.get("/configuracion/plazos").json() == response.json()


def test_r10_plazo_modificado_se_usa_al_crear(cliente):
    _modificar(cliente, "alta", 6)

    ticket = _crear(cliente, "alta")

    assert ticket["vence_en"] == _iso(INICIO + timedelta(hours=6))


def test_r10_plazo_modificado_se_usa_al_cambiar_prioridad(cliente):
    ticket = _crear(cliente, "baja")
    _modificar(cliente, "critica", 2)

    response = cliente.put(f"/tickets/{ticket['id']}/prioridad", json={"prioridad": "critica"})

    assert response.json()["vence_en"] == _iso(INICIO + timedelta(hours=2))


def test_r10_plazo_modificado_sobrevive_al_reinicio(cliente, reloj, reloj_vencimientos):
    # D3 de MDA-4: el plazo modificado se guarda en la base.
    _modificar(cliente, "media", 12)

    reiniciado = con_sesion(create_app(reloj=reloj, reloj_vencimientos=reloj_vencimientos))

    assert reiniciado.get("/configuracion/plazos").json()["media"] == 12


def test_r10_modificar_dos_veces_deja_el_ultimo(cliente):
    _modificar(cliente, "baja", 48)
    _modificar(cliente, "baja", 96)

    assert cliente.get("/configuracion/plazos").json()["baja"] == 96


def test_r11_prioridad_fuera_de_la_lista_devuelve_422_sin_cambios(cliente):
    antes = cliente.get("/configuracion/plazos").json()

    response = _modificar(cliente, "urgente", 2)

    assert response.status_code == 422
    assert cliente.get("/configuracion/plazos").json() == antes


@pytest.mark.parametrize("horas", [0, -1, 2.5, "6", None, True])
def test_r11_horas_invalidas_devuelven_422_sin_cambios(cliente, horas):
    # D5 de MDA-4: entero mayor que cero, como número JSON.
    antes = cliente.get("/configuracion/plazos").json()

    response = _modificar(cliente, "alta", horas)

    assert response.status_code == 422
    assert cliente.get("/configuracion/plazos").json() == antes


def test_r12_modificar_plazo_no_cambia_vencimientos_existentes(cliente):
    ticket = _crear(cliente, "alta")

    _modificar(cliente, "alta", 1)

    assert cliente.get(f"/tickets/{ticket['id']}").json()["vence_en"] == ticket["vence_en"]
    assert ticket["vence_en"] == _iso(INICIO + timedelta(hours=8))
