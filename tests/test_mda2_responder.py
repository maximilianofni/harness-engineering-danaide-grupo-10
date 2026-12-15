"""MDA-2 — Responder un ticket.

R7. Responder un ticket asignado que todavía no tiene respuesta.
R8. Rechazar la respuesta a un ticket sin responsable.
R9. Rechazar una segunda respuesta.
R10. Rechazar la respuesta a un ticket inexistente.
R11. Rechazar una respuesta sin contenido.
R15. Obtener un ticket respondido devuelve su respuesta.

El reloj de prueba da hora(0) a la asignación y hora(1) a la respuesta.
"""

from conftest import hora


def _crear(cliente) -> str:
    return cliente.post("/tickets", json={"titulo": "No anda el correo"}).json()["id"]


def _crear_asignado(cliente) -> str:
    ticket_id = _crear(cliente)
    cliente.post(f"/tickets/{ticket_id}/asignacion", json={"responsable": "ana"})
    return ticket_id


def _responder(cliente, ticket_id: str, contenido: str):
    return cliente.post(f"/tickets/{ticket_id}/respuesta", json={"contenido": contenido})


# T5 — R7, R8, R10, R11 y R15


def test_r7_responde_ticket_asignado(cliente):
    ticket_id = _crear_asignado(cliente)

    response = _responder(cliente, ticket_id, "Reiniciá el router")

    assert response.status_code == 201
    assert response.json()["id"] == ticket_id
    assert response.json()["respuesta"] == {
        "contenido": "Reiniciá el router",
        "respondido_en": hora(1),
        "editado_en": None,
    }


def test_r8_responder_sin_responsable_devuelve_409_sin_cambios(cliente):
    ticket_id = _crear(cliente)

    response = _responder(cliente, ticket_id, "Reiniciá el router")

    assert response.status_code == 409
    assert cliente.get(f"/tickets/{ticket_id}").json()["respuesta"] is None


def test_r10_responder_ticket_inexistente_devuelve_404(cliente):
    assert _responder(cliente, "00000000-0000-0000-0000-000000000000", "Hola").status_code == 404
    assert _responder(cliente, "abc", "Hola").status_code == 404


def test_r11_responder_sin_contenido_devuelve_422_sin_cambios(cliente):
    ticket_id = _crear_asignado(cliente)

    sin_campo = cliente.post(f"/tickets/{ticket_id}/respuesta", json={})
    vacio = _responder(cliente, ticket_id, "")
    espacios = _responder(cliente, ticket_id, "   ")

    assert [sin_campo.status_code, vacio.status_code, espacios.status_code] == [422, 422, 422]
    assert cliente.get(f"/tickets/{ticket_id}").json()["respuesta"] is None


def test_r15_obtener_devuelve_la_respuesta(cliente):
    ticket_id = _crear_asignado(cliente)
    respondido = _responder(cliente, ticket_id, "Reiniciá el router").json()

    ticket = cliente.get(f"/tickets/{ticket_id}").json()

    assert ticket == respondido
    assert ticket["respuesta"]["contenido"] == "Reiniciá el router"
