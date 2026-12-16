"""MDA-5 T3 — Rechazos por datos y niveles.

R4. Un nivel que no es el inmediato superior ni el inferior, o que no es 1, 2 ni 3,
    se rechaza sin modificar el ticket.
R6. Un ticket que no existe se rechaza.
R7. Un cambio sin motivo se rechaza sin modificar el ticket.
D3 (MDA-5): nivel fuera de 1 a 3 o no entero → 422; nivel no contiguo o igual al actual → 409.
D4 (MDA-5): motivo obligatorio, no en blanco, hasta 2000 caracteres → si no, 422.
"""

from uuid import uuid4

import pytest


def _crear(cliente) -> str:
    return cliente.post("/tickets", json={"prioridad": "media", "titulo": "Sin acceso al servidor"}).json()["id"]


def _escalar(cliente, ticket_id: str, nivel, motivo="Requiere acceso al servidor"):
    return cliente.post(f"/tickets/{ticket_id}/escalamiento", json={"nivel": nivel, "motivo": motivo})


def _rechazo_sin_cambios(cliente, ticket_id: str, cuerpo: dict, codigo: int) -> None:
    antes = cliente.get(f"/tickets/{ticket_id}").json()

    response = cliente.post(f"/tickets/{ticket_id}/escalamiento", json=cuerpo)

    assert response.status_code == codigo, response.text
    assert cliente.get(f"/tickets/{ticket_id}").json() == antes


def test_r4_saltar_de_1_a_3_devuelve_409_sin_cambios(cliente):
    ticket_id = _crear(cliente)

    _rechazo_sin_cambios(cliente, ticket_id, {"nivel": 3, "motivo": "Muy urgente"}, 409)


def test_r4_saltar_de_3_a_1_devuelve_409_sin_cambios(cliente):
    ticket_id = _crear(cliente)
    _escalar(cliente, ticket_id, 2)
    _escalar(cliente, ticket_id, 3)

    _rechazo_sin_cambios(cliente, ticket_id, {"nivel": 1, "motivo": "Lo resuelve el nivel 1"}, 409)


def test_r4_bajar_de_nivel_1_devuelve_422(cliente):
    ticket_id = _crear(cliente)

    _rechazo_sin_cambios(cliente, ticket_id, {"nivel": 0, "motivo": "Bajar"}, 422)


def test_r4_subir_de_nivel_3_devuelve_422(cliente):
    ticket_id = _crear(cliente)
    _escalar(cliente, ticket_id, 2)
    _escalar(cliente, ticket_id, 3)

    _rechazo_sin_cambios(cliente, ticket_id, {"nivel": 4, "motivo": "Subir"}, 422)


def test_r4_mismo_nivel_devuelve_409(cliente):
    ticket_id = _crear(cliente)

    _rechazo_sin_cambios(cliente, ticket_id, {"nivel": 1, "motivo": "Sin cambio"}, 409)


@pytest.mark.parametrize("nivel", ["2", 2.5, None, True])
def test_r4_nivel_no_entero_devuelve_422(cliente, nivel):
    ticket_id = _crear(cliente)

    _rechazo_sin_cambios(cliente, ticket_id, {"nivel": nivel, "motivo": "Requiere acceso"}, 422)


def test_r4_sin_nivel_devuelve_422(cliente):
    ticket_id = _crear(cliente)

    _rechazo_sin_cambios(cliente, ticket_id, {"motivo": "Requiere acceso"}, 422)


@pytest.mark.parametrize("ticket_id", [str(uuid4()), "no-es-un-id"])
def test_r6_escalar_ticket_inexistente_devuelve_404(cliente, ticket_id):
    response = _escalar(cliente, ticket_id, 2)

    assert response.status_code == 404
    assert response.json() == {"detail": "Ticket no encontrado"}


@pytest.mark.parametrize("cuerpo", [{"nivel": 2}, {"nivel": 2, "motivo": ""}, {"nivel": 2, "motivo": "   "}])
def test_r7_sin_motivo_devuelve_422_sin_cambios(cliente, cuerpo):
    ticket_id = _crear(cliente)

    _rechazo_sin_cambios(cliente, ticket_id, cuerpo, 422)


def test_r7_motivo_demasiado_largo_devuelve_422(cliente):
    ticket_id = _crear(cliente)

    _rechazo_sin_cambios(cliente, ticket_id, {"nivel": 2, "motivo": "x" * 2001}, 422)


def test_r7_motivo_de_2000_caracteres_se_acepta(cliente):
    ticket_id = _crear(cliente)

    response = _escalar(cliente, ticket_id, 2, "x" * 2000)

    assert response.status_code == 200
    assert response.json()["escalamientos"][0]["motivo"] == "x" * 2000
