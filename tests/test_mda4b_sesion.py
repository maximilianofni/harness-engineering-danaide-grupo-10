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
def app_sin_sesion(reloj, reloj_sesiones) -> TestClient:
    return TestClient(create_app(reloj=reloj, reloj_sesiones=reloj_sesiones))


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
