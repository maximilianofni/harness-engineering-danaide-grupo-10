"""MDA-3 — Cerrar un ticket.

R1. Cerrar un ticket respondido con un motivo de la lista y un comentario opcional.
R2. Registrar la fecha y hora del cierre.
R3. Rechazar el cierre de un ticket sin respuesta.
R4. Rechazar el cierre de un ticket ya cerrado.
R5. Rechazar el cierre de un ticket inexistente.
R6. Rechazar el cierre sin motivo o con un motivo fuera de la lista.
R9. Obtener un ticket cerrado devuelve su estado y su cierre.

El reloj de prueba da hora(0) a la creación (MDA-4), hora(1) a la asignación, hora(2) a la respuesta y hora(3) al cierre.
"""

import pytest
from conftest import hora

from mesa_de_ayuda.repository import SqlTicketRepository, crear_engine
from mesa_de_ayuda.schemas import TicketCreate
from mesa_de_ayuda.service import OperacionNoPermitida, TicketService


def _crear(cliente) -> str:
    return cliente.post("/tickets", json={"prioridad": "media", "titulo": "No anda el correo"}).json()["id"]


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

    assert response.json()["cierre"]["cerrado_en"] == hora(3)


def test_r9_obtener_devuelve_estado_y_cierre(cliente):
    ticket_id = _crear_respondido(cliente)
    _cerrar(cliente, ticket_id, motivo="fuera de alcance", comentario="Pedido de hardware")

    ticket = cliente.get(f"/tickets/{ticket_id}").json()

    assert ticket["estado"] == "cerrado"
    assert ticket["cierre"] == {
        "motivo": "fuera de alcance",
        "comentario": "Pedido de hardware",
        "cerrado_en": hora(3),
    }
    assert cliente.get("/tickets").json()[0]["cierre"] == ticket["cierre"]


# T3 — R3, R5 y R6: rechazos del cierre. Ningún rechazo modifica el ticket.


def _sin_cambios(cliente, ticket_id: str, antes: dict) -> None:
    assert cliente.get(f"/tickets/{ticket_id}").json() == antes


def test_r3_cerrar_sin_respuesta_devuelve_409_sin_cambios(cliente):
    ticket_id = _crear(cliente)
    cliente.post(f"/tickets/{ticket_id}/asignacion", json={"responsable": "ana"})
    antes = cliente.get(f"/tickets/{ticket_id}").json()

    response = _cerrar(cliente, ticket_id, motivo="resuelto")

    assert response.status_code == 409
    _sin_cambios(cliente, ticket_id, antes)


def test_r5_cerrar_ticket_inexistente_devuelve_404(cliente):
    response = _cerrar(cliente, "00000000-0000-0000-0000-000000000000", motivo="resuelto")

    assert response.status_code == 404


def test_r6_cerrar_sin_motivo_devuelve_422_sin_cambios(cliente):
    ticket_id = _crear_respondido(cliente)
    antes = cliente.get(f"/tickets/{ticket_id}").json()

    response = _cerrar(cliente, ticket_id, comentario="Sin motivo")

    assert response.status_code == 422
    _sin_cambios(cliente, ticket_id, antes)


def test_r6_motivo_fuera_de_la_lista_devuelve_422_sin_cambios(cliente):
    ticket_id = _crear_respondido(cliente)
    antes = cliente.get(f"/tickets/{ticket_id}").json()

    response = _cerrar(cliente, ticket_id, motivo="me aburrí")

    assert response.status_code == 422
    _sin_cambios(cliente, ticket_id, antes)


def test_r6_motivo_con_otras_mayusculas_devuelve_422(cliente):
    # D2 de MDA-3: el motivo se compara exacto.
    ticket_id = _crear_respondido(cliente)

    response = _cerrar(cliente, ticket_id, motivo="Resuelto")

    assert response.status_code == 422


def test_r6_motivo_invalido_gana_sobre_ticket_sin_respuesta(cliente):
    # D6 de MDA-3: primero los datos, después el estado.
    ticket_id = _crear(cliente)

    response = _cerrar(cliente, ticket_id, motivo="me aburrí")

    assert response.status_code == 422


def test_r1_comentario_demasiado_largo_devuelve_422_sin_cambios(cliente):
    # D3 de MDA-3: hasta 2000 caracteres.
    ticket_id = _crear_respondido(cliente)
    antes = cliente.get(f"/tickets/{ticket_id}").json()

    response = _cerrar(cliente, ticket_id, motivo="resuelto", comentario="x" * 2001)

    assert response.status_code == 422
    _sin_cambios(cliente, ticket_id, antes)


def test_r1_comentario_de_2000_caracteres_se_acepta(cliente):
    ticket_id = _crear_respondido(cliente)

    response = _cerrar(cliente, ticket_id, motivo="resuelto", comentario="x" * 2000)

    assert response.status_code == 200


# T4 — R4: no se cierra dos veces


def test_r4_cerrar_ticket_cerrado_devuelve_409_sin_cambios(cliente):
    ticket_id = _crear_respondido(cliente)
    _cerrar(cliente, ticket_id, motivo="resuelto", comentario="Primer cierre")
    antes = cliente.get(f"/tickets/{ticket_id}").json()

    response = _cerrar(cliente, ticket_id, motivo="duplicado")

    assert response.status_code == 409
    _sin_cambios(cliente, ticket_id, antes)
    assert antes["cierre"]["motivo"] == "resuelto"
    assert antes["cierre"]["cerrado_en"] == hora(3)


class _RepositorioConCarrera(SqlTicketRepository):
    """Simula otro pedido que cierra justo antes de guardar."""

    def add_cierre(self, ticket_id, motivo, comentario, cerrado_en):
        super().add_cierre(ticket_id, "duplicado", "Cierre del otro pedido", cerrado_en)
        super().add_cierre(ticket_id, motivo, comentario, cerrado_en)


def test_r4_cierres_simultaneos_devuelven_409(base_sqlite_temporal, reloj):
    # D8 de MDA-3: la base asegura un solo cierre por ticket.
    servicio = TicketService(
        _RepositorioConCarrera(crear_engine(base_sqlite_temporal)),
        responsables=("ana",),
        reloj=reloj,
        motivos_cierre=("resuelto", "duplicado"),
    )
    ticket = servicio.create(TicketCreate(titulo="Ticket", prioridad="media"))
    servicio.asignar(str(ticket.id), "ana")
    servicio.responder(str(ticket.id), "Mi respuesta")

    with pytest.raises(OperacionNoPermitida):
        servicio.cerrar(str(ticket.id), "resuelto", None)

    assert servicio.get(str(ticket.id)).cierre.comentario == "Cierre del otro pedido"
