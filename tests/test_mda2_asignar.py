"""MDA-2 — Asignar y reasignar.

R1. Asignar un ticket sin responsable a un responsable de la lista.
R2. Cada asignación queda en el historial con fecha y hora.
R14. Obtener un ticket devuelve su responsable actual y su historial.

Responsables de prueba: ana, bruno y carla (ver conftest.py).
"""

from conftest import hora


def _crear(cliente) -> str:
    return cliente.post("/tickets", json={"prioridad": "media", "titulo": "Sin acceso a la VPN"}).json()["id"]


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

    assert response.json()["asignaciones"] == [{"responsable": "ana", "asignado_en": hora(1)}]


def test_r14_obtener_devuelve_responsable_e_historial(cliente):
    ticket_id = _crear(cliente)
    asignado = _asignar(cliente, ticket_id, "ana").json()

    ticket = cliente.get(f"/tickets/{ticket_id}").json()

    assert ticket == asignado
    assert ticket["responsable"] == "ana"
    assert ticket["asignaciones"] == [{"responsable": "ana", "asignado_en": hora(1)}]


# T3 — R3: reasignar conservando el historial


def test_r3_reasignar_reemplaza_responsable_y_conserva_historial(cliente):
    ticket_id = _crear(cliente)
    _asignar(cliente, ticket_id, "ana")

    response = _asignar(cliente, ticket_id, "bruno")

    assert response.status_code == 200
    assert response.json()["responsable"] == "bruno"
    assert response.json()["asignaciones"] == [
        {"responsable": "ana", "asignado_en": hora(1)},
        {"responsable": "bruno", "asignado_en": hora(2)},
    ]


def test_r3_reasignar_al_mismo_responsable_suma_al_historial(cliente):
    # D8 de MDA-2: se acepta y queda registrado.
    ticket_id = _crear(cliente)
    _asignar(cliente, ticket_id, "ana")

    response = _asignar(cliente, ticket_id, "ana")

    assert response.status_code == 200
    assert response.json()["responsable"] == "ana"
    assert len(response.json()["asignaciones"]) == 2


# T4 — R5 y R6: rechazos de la asignación


def test_r5_asignar_ticket_inexistente_devuelve_404(cliente):
    response = _asignar(cliente, "00000000-0000-0000-0000-000000000000", "ana")

    assert response.status_code == 404


def test_r5_asignar_ticket_con_id_invalido_devuelve_404(cliente):
    # Igual que D4 de MDA-1: un ID con formato inválido no existe.
    response = _asignar(cliente, "abc", "ana")

    assert response.status_code == 404


def test_r6_responsable_fuera_de_la_lista_devuelve_422_sin_cambios(cliente):
    ticket_id = _crear(cliente)
    _asignar(cliente, ticket_id, "ana")
    antes = cliente.get(f"/tickets/{ticket_id}").json()

    response = _asignar(cliente, ticket_id, "zoe")

    assert response.status_code == 422
    assert cliente.get(f"/tickets/{ticket_id}").json() == antes


def test_r6_responsable_con_otras_mayusculas_devuelve_422(cliente):
    # D2 de MDA-2: el nombre se compara exacto.
    ticket_id = _crear(cliente)

    response = _asignar(cliente, ticket_id, "Ana")

    assert response.status_code == 422
    assert cliente.get(f"/tickets/{ticket_id}").json()["asignaciones"] == []


def test_r6_asignar_sin_responsable_devuelve_422_sin_cambios(cliente):
    ticket_id = _crear(cliente)

    sin_campo = cliente.post(f"/tickets/{ticket_id}/asignacion", json={})
    vacio = _asignar(cliente, ticket_id, "")

    assert sin_campo.status_code == 422
    assert vacio.status_code == 422
    assert cliente.get(f"/tickets/{ticket_id}").json()["asignaciones"] == []


# T6 — R4: no se reasigna un ticket con respuesta


def test_r4_reasignar_ticket_con_respuesta_devuelve_409_sin_cambios(cliente):
    ticket_id = _crear(cliente)
    _asignar(cliente, ticket_id, "ana")
    respondido = cliente.post(f"/tickets/{ticket_id}/respuesta", json={"contenido": "Listo"}).json()

    response = _asignar(cliente, ticket_id, "bruno")

    assert response.status_code == 409
    assert cliente.get(f"/tickets/{ticket_id}").json() == respondido
