"""MDA-4b — Sesión.

R1. Un usuario activo con usuario y contraseña correctos obtiene una sesión de 12 horas.
R2. Rechazar el inicio de sesión sin indicar qué dato falló.
"""

from datetime import timedelta

import pytest
from conftest import ADMIN, CONTRASENA_ADMIN, INICIO
from fastapi.testclient import TestClient

from mesa_de_ayuda.app import create_app


@pytest.fixture
def app_sin_sesion(reloj, reloj_sesiones, reloj_vencimientos) -> TestClient:
    return TestClient(create_app(reloj=reloj, reloj_sesiones=reloj_sesiones, reloj_vencimientos=reloj_vencimientos))


def _iniciar(cliente, usuario: str, contrasena: str):
    return cliente.post("/sesiones", json={"usuario": usuario, "contrasena": contrasena})


# T2 — R1 y R2


def test_r1_iniciar_sesion_devuelve_token_que_vence_en_12_horas(app_sin_sesion):
    response = _iniciar(app_sin_sesion, ADMIN, CONTRASENA_ADMIN)

    assert response.status_code == 201
    sesion = response.json()
    assert len(sesion["token"]) >= 32
    assert sesion["vence_en"] == (INICIO + timedelta(hours=12)).isoformat().replace("+00:00", "Z")
    assert (sesion["usuario"], sesion["rol"]) == (ADMIN, "operaciones")


def test_r1_cada_inicio_de_sesion_da_un_token_distinto(app_sin_sesion):
    uno = _iniciar(app_sin_sesion, ADMIN, CONTRASENA_ADMIN).json()["token"]
    otro = _iniciar(app_sin_sesion, ADMIN, CONTRASENA_ADMIN).json()["token"]

    assert uno != otro


def test_r2_usuario_inexistente_devuelve_401(app_sin_sesion):
    response = _iniciar(app_sin_sesion, "nadie", CONTRASENA_ADMIN)

    assert response.status_code == 401


def test_r2_contrasena_incorrecta_devuelve_401_con_el_mismo_mensaje(app_sin_sesion):
    inexistente = _iniciar(app_sin_sesion, "nadie", CONTRASENA_ADMIN)
    incorrecta = _iniciar(app_sin_sesion, ADMIN, "otra-contrasena-1")

    assert incorrecta.status_code == 401
    assert incorrecta.json() == inexistente.json()


def test_r2_sin_datos_devuelve_422(app_sin_sesion):
    assert app_sin_sesion.post("/sesiones", json={}).status_code == 422


# T3 — R3: toda la API pide sesión


def _rutas(app):
    """Todas las rutas de la API, según su esquema OpenAPI, con valores de ejemplo en los parámetros.

    El esquema no incluye las rutas de la documentación que genera FastAPI (/docs, /openapi.json).
    """
    valores = {"ticket_id": "00000000-0000-0000-0000-000000000000", "prioridad": "alta", "usuario": "sofia"}
    for ruta, operaciones in app.openapi()["paths"].items():
        for metodo in operaciones:
            yield metodo.upper(), ruta.format(**valores)


def test_r3_todas_las_rutas_sin_sesion_devuelven_401(reloj, reloj_sesiones, reloj_vencimientos):
    app = create_app(reloj=reloj, reloj_sesiones=reloj_sesiones, reloj_vencimientos=reloj_vencimientos)
    cliente = TestClient(app)
    rutas = list(_rutas(app))

    abiertas = [(metodo, ruta) for metodo, ruta in rutas if cliente.request(metodo, ruta).status_code != 401]

    assert abiertas == [("POST", "/sesiones")]
    assert len(rutas) > 10


def test_r3_token_invalido_devuelve_401(app_sin_sesion):
    response = app_sin_sesion.get("/tickets", headers={"Authorization": "Bearer token-inventado"})

    assert response.status_code == 401


def test_r3_sesion_vencida_devuelve_401(app_sin_sesion, reloj_sesiones):
    token = _iniciar(app_sin_sesion, ADMIN, CONTRASENA_ADMIN).json()["token"]
    reloj_sesiones.avanzar(hours=12)

    response = app_sin_sesion.get("/tickets", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 401


def test_r3_sesion_justo_antes_de_vencer_es_valida(app_sin_sesion, reloj_sesiones):
    token = _iniciar(app_sin_sesion, ADMIN, CONTRASENA_ADMIN).json()["token"]
    reloj_sesiones.avanzar(hours=12, seconds=-1)

    response = app_sin_sesion.get("/tickets", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200


def test_r3_crear_sin_sesion_no_crea_el_ticket(app_sin_sesion):
    response = app_sin_sesion.post("/tickets", json={"titulo": "Sin sesión", "prioridad": "alta"})

    assert response.status_code == 401
    token = _iniciar(app_sin_sesion, ADMIN, CONTRASENA_ADMIN).json()["token"]
    assert app_sin_sesion.get("/tickets", headers={"Authorization": f"Bearer {token}"}).json() == []
