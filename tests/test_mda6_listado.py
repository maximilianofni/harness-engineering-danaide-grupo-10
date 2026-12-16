"""MDA-6 T6 — Orden y filtro del listado.

R11. Primero los vencidos sin respuesta, del vencimiento más antiguo al más reciente;
     después los demás, en orden de creación.
R12. Pidiendo solo los vencidos, devuelve solo los tickets con la marca.
D9 (MDA-6): con el mismo vencimiento, va primero el creado antes.
D10 (MDA-6): `?vencido=true` o `?vencido=false`; otro valor → 422.

Plazos: crítica 4 h, alta 8 h, media 24 h, baja 72 h.
"""

from datetime import timedelta

from conftest import INICIO


def _crear(cliente, titulo: str, prioridad: str) -> str:
    return cliente.post("/tickets", json={"prioridad": prioridad, "titulo": titulo}).json()["id"]


def _titulos(cliente, consulta: str = "") -> list[str]:
    return [ticket["titulo"] for ticket in cliente.get(f"/tickets{consulta}").json()]


def test_r11_vencidos_sin_respuesta_primero_del_mas_atrasado(cliente, reloj_vencimientos):
    _crear(cliente, "baja", "baja")
    _crear(cliente, "media", "media")
    _crear(cliente, "alta", "alta")
    _crear(cliente, "critica", "critica")

    reloj_vencimientos.avanzar(hours=10)

    assert _titulos(cliente) == ["critica", "alta", "baja", "media"]


def test_r11_mismo_vencimiento_va_primero_el_creado_antes(cliente, reloj, reloj_vencimientos):
    _crear(cliente, "primero", "critica")
    reloj.siguiente = INICIO
    _crear(cliente, "segundo", "critica")

    reloj_vencimientos.avanzar(hours=5)

    assert _titulos(cliente) == ["primero", "segundo"]


def test_r11_respondidos_tarde_van_en_orden_de_creacion(cliente, reloj, reloj_vencimientos):
    respondido_tarde = _crear(cliente, "respondido tarde", "critica")
    _crear(cliente, "no vencido", "baja")
    _crear(cliente, "vencido sin respuesta", "critica")
    reloj.siguiente = INICIO + timedelta(hours=5)
    cliente.post(f"/tickets/{respondido_tarde}/asignacion", json={"responsable": "ana"})
    cliente.post(f"/tickets/{respondido_tarde}/respuesta", json={"contenido": "Listo, tarde"})

    reloj_vencimientos.avanzar(hours=6)

    assert _titulos(cliente) == ["vencido sin respuesta", "respondido tarde", "no vencido"]


def test_r11_sin_vencidos_mantiene_el_orden_de_creacion(cliente):
    for titulo, prioridad in (("uno", "baja"), ("dos", "critica"), ("tres", "media")):
        _crear(cliente, titulo, prioridad)

    assert _titulos(cliente) == ["uno", "dos", "tres"]


def test_r12_filtrar_vencidos(cliente, reloj, reloj_vencimientos):
    respondido_tarde = _crear(cliente, "respondido tarde", "critica")
    _crear(cliente, "no vencido", "baja")
    _crear(cliente, "vencido sin respuesta", "critica")
    reloj.siguiente = INICIO + timedelta(hours=5)
    cliente.post(f"/tickets/{respondido_tarde}/asignacion", json={"responsable": "ana"})
    cliente.post(f"/tickets/{respondido_tarde}/respuesta", json={"contenido": "Listo, tarde"})

    reloj_vencimientos.avanzar(hours=6)

    assert _titulos(cliente, "?vencido=true") == ["vencido sin respuesta", "respondido tarde"]


def test_r12_filtrar_no_vencidos(cliente, reloj_vencimientos):
    _crear(cliente, "vencido", "critica")
    _crear(cliente, "no vencido 1", "baja")
    _crear(cliente, "no vencido 2", "media")

    reloj_vencimientos.avanzar(hours=5)

    assert _titulos(cliente, "?vencido=false") == ["no vencido 1", "no vencido 2"]


def test_r12_filtro_invalido_devuelve_422(cliente):
    _crear(cliente, "uno", "baja")

    assert cliente.get("/tickets?vencido=talvez").status_code == 422
