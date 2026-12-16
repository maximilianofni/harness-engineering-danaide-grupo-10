"""MDA-5 T1 — Base: nivel inicial y formato del ticket.

R1. Cuando se crea un ticket, el sistema deberá asignarle el nivel 1.
R9, parcial: un ticket sin escalar devuelve nivel 1 y un historial vacío.
D1 (MDA-5): el nivel se deduce del historial; un ticket anterior a MDA-5 está en nivel 1.
"""


def _crear(cliente) -> dict:
    return cliente.post("/tickets", json={"prioridad": "media", "titulo": "Sin acceso al servidor"}).json()


def test_r1_ticket_nuevo_esta_en_nivel_1(cliente):
    creado = _crear(cliente)

    assert creado["nivel"] == 1
    assert cliente.get(f"/tickets/{creado['id']}").json()["nivel"] == 1


def test_r9_ticket_nuevo_no_tiene_escalamientos(cliente):
    creado = _crear(cliente)

    assert cliente.get(f"/tickets/{creado['id']}").json()["escalamientos"] == []
    assert cliente.get("/tickets").json()[0]["escalamientos"] == []


def test_r1_ticket_anterior_a_mda5_esta_en_nivel_1(cliente, base_sqlite_temporal):
    # D1 de MDA-5: un ticket guardado sin escalamientos, como los creados antes de MDA-5.
    from uuid import uuid4

    from sqlalchemy import insert

    from mesa_de_ayuda.repository import crear_engine, tickets

    ticket_id = uuid4()
    with crear_engine(base_sqlite_temporal).begin() as conn:
        conn.execute(insert(tickets).values(id=ticket_id, titulo="Ticket viejo", descripcion=None))

    ticket = cliente.get(f"/tickets/{ticket_id}").json()

    assert (ticket["nivel"], ticket["escalamientos"]) == (1, [])
