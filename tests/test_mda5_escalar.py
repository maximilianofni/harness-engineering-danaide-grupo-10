"""MDA-5 T2 — Subir y bajar de nivel con historial.

R2. Cambiar un ticket sin respuesta al nivel inmediato superior o inferior, con un
    motivo, registra el nuevo nivel como nivel actual.
R3. Cada cambio guarda nivel anterior, nivel nuevo, motivo, fecha y hora y usuario.
R9. Obtener un ticket devuelve su nivel actual y su historial de escalamientos.
D2 (MDA-5): la solicitud indica el nivel de destino. D6: devuelve 200 con el ticket.
"""

from conftest import ADMIN, hora


def _crear(cliente) -> str:
    # El reloj de prueba da hora(0) a la creación del ticket.
    return cliente.post("/tickets", json={"prioridad": "media", "titulo": "Sin acceso al servidor"}).json()["id"]


def _escalar(cliente, ticket_id: str, nivel, motivo="Requiere acceso al servidor"):
    return cliente.post(f"/tickets/{ticket_id}/escalamiento", json={"nivel": nivel, "motivo": motivo})


def test_r2_sube_de_nivel_1_a_2(cliente):
    ticket_id = _crear(cliente)

    response = _escalar(cliente, ticket_id, 2)

    assert response.status_code == 200
    assert response.json()["nivel"] == 2
    assert cliente.get(f"/tickets/{ticket_id}").json()["nivel"] == 2


def test_r2_sube_hasta_nivel_3_y_baja_a_2(cliente):
    ticket_id = _crear(cliente)

    assert _escalar(cliente, ticket_id, 2).json()["nivel"] == 2
    assert _escalar(cliente, ticket_id, 3).json()["nivel"] == 3
    assert _escalar(cliente, ticket_id, 2, "No hacía falta el nivel 3").json()["nivel"] == 2
    assert _escalar(cliente, ticket_id, 1, "Lo resuelve el nivel 1").json()["nivel"] == 1


def test_r3_historial_guarda_niveles_motivo_hora_y_usuario(cliente):
    ticket_id = _crear(cliente)

    ticket = _escalar(cliente, ticket_id, 2, "Requiere acceso al servidor").json()

    assert ticket["escalamientos"] == [
        {
            "nivel_anterior": 1,
            "nivel_nuevo": 2,
            "motivo": "Requiere acceso al servidor",
            "escalado_en": hora(1),
            "usuario": ADMIN,
        }
    ]


def test_r3_historial_conserva_el_orden(cliente):
    ticket_id = _crear(cliente)
    _escalar(cliente, ticket_id, 2, "Primero")
    _escalar(cliente, ticket_id, 3, "Segundo")
    _escalar(cliente, ticket_id, 2, "Tercero")

    historial = cliente.get(f"/tickets/{ticket_id}").json()["escalamientos"]

    assert [(e["nivel_anterior"], e["nivel_nuevo"], e["motivo"], e["escalado_en"]) for e in historial] == [
        (1, 2, "Primero", hora(1)),
        (2, 3, "Segundo", hora(2)),
        (3, 2, "Tercero", hora(3)),
    ]


def test_r9_obtener_devuelve_nivel_e_historial(cliente):
    escalado = _crear(cliente)
    sin_escalar = _crear(cliente)
    _escalar(cliente, escalado, 2)

    obtenido = cliente.get(f"/tickets/{escalado}").json()
    listado = {ticket["id"]: ticket for ticket in cliente.get("/tickets").json()}

    assert (obtenido["nivel"], len(obtenido["escalamientos"])) == (2, 1)
    assert listado[escalado] == obtenido
    assert (listado[sin_escalar]["nivel"], listado[sin_escalar]["escalamientos"]) == (1, [])
