"""MDA-3 — Cerrar un ticket.

R1. Cerrar un ticket respondido con un motivo de la lista y un comentario opcional.
R2. Registrar la fecha y hora del cierre.
R9. Obtener un ticket cerrado devuelve su estado y su cierre.

El reloj de prueba da hora(0) a la asignación, hora(1) a la respuesta y hora(2) al cierre.
"""

from conftest import hora


def _crear(cliente) -> str:
    return cliente.post("/tickets", json={"titulo": "No anda el correo"}).json()["id"]


def _crear_respondido(cliente) -> str:
    ticket_id = _crear(cliente)
    cliente.post(f"/tickets/{ticket_id}/asignacion", json={"responsable": "ana"})
    cliente.post(f"/tickets/{ticket_id}/respuesta", json={"contenido": "Reiniciá el router"})
    return ticket_id


def _cerrar(cliente, ticket_id: str, **datos):
    return cliente.post(f"/tickets/{ticket_id}/cierre", json=datos)


# T2 — R1, R2 y R9


def test_r1_cierra_ticket_respondido_con_motivo_de_la_lista(cliente):
    ticket_id = _crear_respondido(cliente)

    response = _cerrar(cliente, ticket_id, motivo="resuelto")

    assert response.status_code == 200
    assert response.json()["id"] == ticket_id
    assert response.json()["estado"] == "cerrado"
    assert response.json()["cierre"]["motivo"] == "resuelto"
    assert response.json()["cierre"]["comentario"] is None


def test_r1_cierre_guarda_el_comentario(cliente):
    ticket_id = _crear_respondido(cliente)

    response = _cerrar(cliente, ticket_id, motivo="resuelto", comentario="El usuario confirmó")

    assert response.json()["cierre"]["comentario"] == "El usuario confirmó"


def test_r1_comentario_en_blanco_se_guarda_como_null(cliente):
    # D3 de MDA-3.
    ticket_id = _crear_respondido(cliente)

    response = _cerrar(cliente, ticket_id, motivo="resuelto", comentario="   ")

    assert response.status_code == 200
    assert response.json()["cierre"]["comentario"] is None


def test_r2_cierre_registra_fecha_y_hora(cliente):
    ticket_id = _crear_respondido(cliente)

    response = _cerrar(cliente, ticket_id, motivo="duplicado")

    assert response.json()["cierre"]["cerrado_en"] == hora(2)


def test_r9_obtener_devuelve_estado_y_cierre(cliente):
    ticket_id = _crear_respondido(cliente)
    _cerrar(cliente, ticket_id, motivo="fuera de alcance", comentario="Pedido de hardware")

    ticket = cliente.get(f"/tickets/{ticket_id}").json()

    assert ticket["estado"] == "cerrado"
    assert ticket["cierre"] == {
        "motivo": "fuera de alcance",
        "comentario": "Pedido de hardware",
        "cerrado_en": hora(2),
    }
    assert cliente.get("/tickets").json()[0]["cierre"] == ticket["cierre"]
