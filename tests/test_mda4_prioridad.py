"""MDA-4 — Prioridad y vencimiento de un ticket.

R1. Crear un ticket con una prioridad de la lista.
R2. Rechazar la creación sin prioridad o con una prioridad fuera de la lista.
R3. Registrar la creación y calcular el vencimiento: creación más el plazo de la prioridad.
R13. Obtener un ticket devuelve su prioridad, su creación y su vencimiento.

El reloj de prueba da hora(0) a la creación del primer ticket.
"""

from datetime import datetime, timedelta

import pytest
from conftest import INICIO, hora


def _crear(cliente, prioridad: str = "media"):
    return cliente.post("/tickets", json={"titulo": "Servidor caído", "prioridad": prioridad})


def _iso(momento: datetime) -> str:
    return momento.isoformat().replace("+00:00", "Z")


# T2 — R1, R3 y R13


def test_r1_crea_ticket_con_prioridad(cliente):
    response = _crear(cliente, "alta")

    assert response.status_code == 201
    assert response.json()["prioridad"] == "alta"


def test_r3_vencimiento_es_creacion_mas_plazo(cliente):
    ticket = _crear(cliente, "alta").json()

    assert ticket["creado_en"] == hora(0)
    assert ticket["vence_en"] == _iso(INICIO + timedelta(hours=8))


@pytest.mark.parametrize("prioridad, horas", [("critica", 4), ("alta", 8), ("media", 24), ("baja", 72)])
def test_r3_cada_prioridad_usa_su_plazo(cliente, prioridad, horas):
    ticket = _crear(cliente, prioridad).json()

    assert ticket["vence_en"] == _iso(INICIO + timedelta(hours=horas))


def test_r13_obtener_devuelve_prioridad_creacion_y_vencimiento(cliente):
    creado = _crear(cliente, "critica").json()

    ticket = cliente.get(f"/tickets/{creado['id']}").json()

    esperado = {"prioridad": "critica", "creado_en": hora(0), "vence_en": _iso(INICIO + timedelta(hours=4))}
    assert {clave: ticket[clave] for clave in esperado} == esperado
    listado = cliente.get("/tickets").json()[0]
    assert {clave: listado[clave] for clave in esperado} == esperado


# T3 — R2: prioridad obligatoria al crear


def test_r2_crear_sin_prioridad_devuelve_422_y_no_crea(cliente):
    response = cliente.post("/tickets", json={"titulo": "Servidor caído"})

    assert response.status_code == 422
    assert cliente.get("/tickets").json() == []


def test_r2_prioridad_fuera_de_la_lista_devuelve_422_y_no_crea(cliente):
    response = _crear(cliente, "urgente")

    assert response.status_code == 422
    assert cliente.get("/tickets").json() == []


@pytest.mark.parametrize("prioridad", ["crítica", "Alta", "MEDIA", ""])
def test_r2_prioridad_con_tilde_o_mayusculas_devuelve_422(cliente, prioridad):
    # D1 de MDA-4: sin tilde, en minúsculas y comparada exacto.
    assert _crear(cliente, prioridad).status_code == 422
