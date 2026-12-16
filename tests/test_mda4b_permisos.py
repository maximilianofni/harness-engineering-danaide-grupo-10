"""MDA-4b — Permisos por rol.

R5. Soporte opera los tickets y consulta los plazos.
R6. Soporte no modifica plazos ni gestiona usuarios.
R7. Operaciones puede todo lo de soporte, y además modificar plazos y gestionar usuarios.
"""


# T4 — R5, R6 y R7


def test_r5_soporte_opera_un_ticket_completo(cliente_soporte):
    creado = cliente_soporte.post("/tickets", json={"titulo": "Wifi lento", "prioridad": "baja"})
    ticket_id = creado.json()["id"]

    pasos = [
        creado,
        cliente_soporte.get("/tickets"),
        cliente_soporte.get(f"/tickets/{ticket_id}"),
        cliente_soporte.put(f"/tickets/{ticket_id}/prioridad", json={"prioridad": "alta"}),
        cliente_soporte.post(f"/tickets/{ticket_id}/asignacion", json={"responsable": "ana"}),
        cliente_soporte.post(f"/tickets/{ticket_id}/respuesta", json={"contenido": "Reiniciá el router"}),
        cliente_soporte.put(f"/tickets/{ticket_id}/respuesta", json={"contenido": "Reiniciá el router y el AP"}),
        cliente_soporte.post(f"/tickets/{ticket_id}/cierre", json={"motivo": "resuelto"}),
    ]

    assert [paso.status_code for paso in pasos] == [201, 200, 200, 200, 200, 201, 200, 200]
    assert pasos[-1].json()["estado"] == "cerrado"


def test_r5_soporte_consulta_los_plazos(cliente_soporte):
    response = cliente_soporte.get("/configuracion/plazos")

    assert response.status_code == 200
    assert response.json()["critica"] == 4


def test_r6_soporte_no_modifica_plazos_403_sin_cambios(cliente_soporte):
    antes = cliente_soporte.get("/configuracion/plazos").json()

    response = cliente_soporte.put("/configuracion/plazos/critica", json={"horas": 1})

    assert response.status_code == 403
    assert cliente_soporte.get("/configuracion/plazos").json() == antes


def test_r7_operaciones_modifica_plazos(cliente):
    response = cliente.put("/configuracion/plazos/critica", json={"horas": 2})

    assert response.status_code == 200
    assert response.json()["critica"] == 2


def test_r7_operaciones_opera_tickets(cliente):
    creado = cliente.post("/tickets", json={"titulo": "Wifi lento", "prioridad": "baja"})

    assert creado.status_code == 201
