"""MDA-2 — Asignar y reasignar.

R1. Asignar un ticket sin responsable a un responsable de la lista.
R2. Cada asignación queda en el historial con fecha y hora.
R14. Obtener un ticket devuelve su responsable actual y su historial.

Responsables de prueba: ana, bruno y carla (ver conftest.py).
"""

from conftest import hora


def _crear(cliente) -> str:
    return cliente.post("/tickets", json={"titulo": "Sin acceso a la VPN"}).json()["id"]


def _asignar(cliente, ticket_id: str, responsable: str):
    return cliente.post(f"/tickets/{ticket_id}/asignacion", json={"responsable": responsable})


# T2 — R1, R2 y R14


def test_r1_asigna_responsable_de_la_lista(cliente):
    ticket_id = _crear(cliente)

    response = _asignar(cliente, ticket_id, "ana")

    assert response.status_code == 200
    assert response.json()["id"] == ticket_id
    assert response.json()["responsable"] == "ana"


def test_r2_asignacion_queda_en_historial_con_fecha_y_hora(cliente):
    ticket_id = _crear(cliente)

    response = _asignar(cliente, ticket_id, "ana")

    assert response.json()["asignaciones"] == [{"responsable": "ana", "asignado_en": hora(0)}]


def test_r14_obtener_devuelve_responsable_e_historial(cliente):
    ticket_id = _crear(cliente)
    asignado = _asignar(cliente, ticket_id, "ana").json()

    ticket = cliente.get(f"/tickets/{ticket_id}").json()

    assert ticket == asignado
    assert ticket["responsable"] == "ana"
    assert ticket["asignaciones"] == [{"responsable": "ana", "asignado_en": hora(0)}]


# T3 — R3: reasignar conservando el historial


def test_r3_reasignar_reemplaza_responsable_y_conserva_historial(cliente):
    ticket_id = _crear(cliente)
    _asignar(cliente, ticket_id, "ana")

    response = _asignar(cliente, ticket_id, "bruno")

    assert response.status_code == 200
    assert response.json()["responsable"] == "bruno"
    assert response.json()["asignaciones"] == [
        {"responsable": "ana", "asignado_en": hora(0)},
        {"responsable": "bruno", "asignado_en": hora(1)},
    ]


def test_r3_reasignar_al_mismo_responsable_suma_al_historial(cliente):
    # D8 de MDA-2: se acepta y queda registrado.
    ticket_id = _crear(cliente)
    _asignar(cliente, ticket_id, "ana")

    response = _asignar(cliente, ticket_id, "ana")

    assert response.status_code == 200
    assert response.json()["responsable"] == "ana"
    assert len(response.json()["asignaciones"]) == 2
