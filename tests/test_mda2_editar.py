"""MDA-2 — Editar la respuesta.

R12. Editar la respuesta de un ticket no cerrado reemplaza el contenido y
     registra la fecha y hora de esa edición en lugar de la anterior.
R13. Borrar la respuesta se rechaza.
R15. Obtener un ticket respondido devuelve la hora de la última edición.

El reloj de prueba da hora(0) a la creación (MDA-4), hora(1) a la asignación, hora(2) a la respuesta y
hora(3), hora(4)... a las ediciones.
"""

from conftest import hora


def _crear_respondido(cliente) -> str:
    ticket_id = cliente.post("/tickets", json={"prioridad": "media", "titulo": "Pantalla azul"}).json()["id"]
    cliente.post(f"/tickets/{ticket_id}/asignacion", json={"responsable": "ana"})
    cliente.post(f"/tickets/{ticket_id}/respuesta", json={"contenido": "Actualizá los drivers"})
    return ticket_id


def _editar(cliente, ticket_id: str, contenido: str):
    return cliente.put(f"/tickets/{ticket_id}/respuesta", json={"contenido": contenido})


# T7 — R12 y R15


def test_r12_editar_reemplaza_contenido_y_registra_hora(cliente):
    ticket_id = _crear_respondido(cliente)

    response = _editar(cliente, ticket_id, "Actualizá los drivers de video")

    assert response.status_code == 200
    assert response.json()["respuesta"] == {
        "contenido": "Actualizá los drivers de video",
        "respondido_en": hora(2),
        "editado_en": hora(3),
    }


def test_r12_segunda_edicion_reemplaza_la_hora_anterior(cliente):
    ticket_id = _crear_respondido(cliente)
    _editar(cliente, ticket_id, "Primera edición")

    response = _editar(cliente, ticket_id, "Segunda edición")

    assert response.json()["respuesta"]["contenido"] == "Segunda edición"
    assert response.json()["respuesta"]["editado_en"] == hora(4)


def test_r12_editar_sin_respuesta_devuelve_404(cliente):
    # D7 de MDA-2: no hay respuesta que editar.
    ticket_id = cliente.post("/tickets", json={"prioridad": "media", "titulo": "Pantalla azul"}).json()["id"]
    cliente.post(f"/tickets/{ticket_id}/asignacion", json={"responsable": "ana"})

    assert _editar(cliente, ticket_id, "Hola").status_code == 404
    assert cliente.get(f"/tickets/{ticket_id}").json()["respuesta"] is None


def test_r12_editar_ticket_inexistente_devuelve_404(cliente):
    assert _editar(cliente, "00000000-0000-0000-0000-000000000000", "Hola").status_code == 404
    assert _editar(cliente, "abc", "Hola").status_code == 404


def test_r12_editar_sin_contenido_devuelve_422_sin_cambios(cliente):
    ticket_id = _crear_respondido(cliente)
    antes = cliente.get(f"/tickets/{ticket_id}").json()

    assert _editar(cliente, ticket_id, "   ").status_code == 422
    assert cliente.get(f"/tickets/{ticket_id}").json() == antes


def test_r15_obtener_devuelve_la_hora_de_la_ultima_edicion(cliente):
    ticket_id = _crear_respondido(cliente)
    _editar(cliente, ticket_id, "Primera edición")
    editado = _editar(cliente, ticket_id, "Segunda edición").json()

    ticket = cliente.get(f"/tickets/{ticket_id}").json()

    assert ticket == editado
    assert ticket["respuesta"]["editado_en"] == hora(4)


# T8 — R13: no se puede borrar la respuesta


def test_r13_borrar_respuesta_devuelve_405_y_no_la_borra(cliente):
    ticket_id = _crear_respondido(cliente)
    antes = cliente.get(f"/tickets/{ticket_id}").json()

    response = cliente.delete(f"/tickets/{ticket_id}/respuesta")

    assert response.status_code == 405
    assert cliente.get(f"/tickets/{ticket_id}").json() == antes
    assert antes["respuesta"]["contenido"] == "Actualizá los drivers"
