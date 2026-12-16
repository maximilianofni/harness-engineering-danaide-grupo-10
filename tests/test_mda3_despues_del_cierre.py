"""MDA-3 — Después del cierre.

R7. Rechazar la edición de la respuesta de un ticket cerrado.
R8. Rechazar la reapertura de un ticket cerrado.
Además: las reglas de MDA-2 (R4 y R9) siguen rechazando reasignar y volver a
responder un ticket cerrado.

El reloj de prueba da hora(0) a la creación (MDA-4), hora(1) a la asignación, hora(2) a la respuesta y hora(3)
a la primera operación siguiente.
"""

from conftest import hora


def _crear_respondido(cliente) -> str:
    ticket_id = cliente.post("/tickets", json={"prioridad": "media", "titulo": "No anda el correo"}).json()["id"]
    cliente.post(f"/tickets/{ticket_id}/asignacion", json={"responsable": "ana"})
    cliente.post(f"/tickets/{ticket_id}/respuesta", json={"contenido": "Reiniciá el router"})
    return ticket_id


def _crear_cerrado(cliente) -> str:
    ticket_id = _crear_respondido(cliente)
    cliente.post(f"/tickets/{ticket_id}/cierre", json={"motivo": "resuelto"})
    return ticket_id


def _editar(cliente, ticket_id: str, contenido: str):
    return cliente.put(f"/tickets/{ticket_id}/respuesta", json={"contenido": contenido})


# T5 — R7


def test_r7_editar_respuesta_de_ticket_cerrado_devuelve_409_sin_cambios(cliente):
    ticket_id = _crear_cerrado(cliente)
    antes = cliente.get(f"/tickets/{ticket_id}").json()

    response = _editar(cliente, ticket_id, "Otra respuesta")

    assert response.status_code == 409
    despues = cliente.get(f"/tickets/{ticket_id}").json()
    assert despues == antes
    assert despues["respuesta"]["contenido"] == "Reiniciá el router"
    assert despues["respuesta"]["editado_en"] is None


def test_r7_se_puede_editar_antes_de_cerrar(cliente):
    ticket_id = _crear_respondido(cliente)

    response = _editar(cliente, ticket_id, "Reiniciá el router y el módem")
    cliente.post(f"/tickets/{ticket_id}/cierre", json={"motivo": "resuelto"})

    assert response.status_code == 200
    ticket = cliente.get(f"/tickets/{ticket_id}").json()
    assert ticket["respuesta"]["contenido"] == "Reiniciá el router y el módem"
    assert ticket["respuesta"]["editado_en"] == hora(3)
    assert ticket["cierre"]["cerrado_en"] == hora(4)


# T6 — R8 y reglas de MDA-2 sobre un ticket cerrado


def test_r8_reabrir_devuelve_405_y_sigue_cerrado(cliente):
    ticket_id = _crear_cerrado(cliente)
    antes = cliente.get(f"/tickets/{ticket_id}").json()

    response = cliente.delete(f"/tickets/{ticket_id}/cierre")

    assert response.status_code == 405
    assert cliente.get(f"/tickets/{ticket_id}").json() == antes
    assert antes["estado"] == "cerrado"


def test_ticket_cerrado_no_se_puede_reasignar(cliente):
    ticket_id = _crear_cerrado(cliente)
    antes = cliente.get(f"/tickets/{ticket_id}").json()

    response = cliente.post(f"/tickets/{ticket_id}/asignacion", json={"responsable": "bruno"})

    assert response.status_code == 409
    assert cliente.get(f"/tickets/{ticket_id}").json() == antes


def test_ticket_cerrado_no_se_puede_volver_a_responder(cliente):
    ticket_id = _crear_cerrado(cliente)
    antes = cliente.get(f"/tickets/{ticket_id}").json()

    response = cliente.post(f"/tickets/{ticket_id}/respuesta", json={"contenido": "Otra"})

    assert response.status_code == 409
    assert cliente.get(f"/tickets/{ticket_id}").json() == antes
