"""Configuración común de tests.

Cada test usa su propia base SQLite en un directorio temporal (constitución:
SQLite para tests). Así cada `create_app()` arranca sin tickets.

Para MDA-2: `reloj` da horas UTC fijas que avanzan un minuto por uso (D3 de
MDA-2) y `cliente` es una app con los responsables sintéticos ana, bruno y carla
y, desde MDA-3, con los motivos de cierre resuelto, duplicado y fuera de alcance.

Desde MDA-4b toda la API pide sesión: `cliente` y `con_sesion` inician sesión
como el primer usuario de operaciones (D9 de MDA-4b). `reloj_sesiones` es el
reloj de las sesiones, que el test mueve a mano (D8 de MDA-4b).

Desde MDA-6, `reloj_vencimientos` da la hora para la marca de vencido y para el
revisor de vencimientos. También es fijo y se mueve a mano (D8 de MDA-6).
"""

from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from mesa_de_ayuda.app import create_app

RESPONSABLES = "ana,bruno,carla"
MOTIVOS_CIERRE = "resuelto,duplicado,fuera de alcance"
ADMIN = "sofia"
CONTRASENA_ADMIN = "contrasena-de-prueba-1"
SOPORTE = "martin"
CONTRASENA_SOPORTE = "contrasena-de-prueba-2"
INICIO = datetime(2026, 12, 15, 13, 0, tzinfo=timezone.utc)


@pytest.fixture(autouse=True)
def base_sqlite_temporal(tmp_path, monkeypatch):
    url = f"sqlite:///{(tmp_path / 'mesa_de_ayuda.db').as_posix()}"
    monkeypatch.setenv("DATABASE_URL", url)
    # MDA-4b. Primer usuario de operaciones, sintético (D4 de MDA-4b).
    monkeypatch.setenv("MESA_DE_AYUDA_ADMIN_USUARIO", ADMIN)
    monkeypatch.setenv("MESA_DE_AYUDA_ADMIN_CONTRASENA", CONTRASENA_ADMIN)
    return url


class RelojDePrueba:
    def __init__(self) -> None:
        self.siguiente = INICIO

    def __call__(self) -> datetime:
        actual = self.siguiente
        self.siguiente += timedelta(minutes=1)
        return actual


def hora(minuto: int) -> str:
    """Hora que el reloj de prueba da en su uso número `minuto` (desde 0), en JSON."""
    return (INICIO + timedelta(minutes=minuto)).isoformat().replace("+00:00", "Z")


@pytest.fixture
def reloj() -> RelojDePrueba:
    return RelojDePrueba()


class RelojDeSesiones:
    """Reloj de las sesiones (D8 de MDA-4b): no avanza solo, el test lo mueve con `avanzar`."""

    def __init__(self) -> None:
        self.ahora = INICIO

    def __call__(self) -> datetime:
        return self.ahora

    def avanzar(self, **tiempo) -> None:
        self.ahora += timedelta(**tiempo)


@pytest.fixture
def reloj_sesiones() -> RelojDeSesiones:
    return RelojDeSesiones()


@pytest.fixture
def reloj_vencimientos() -> RelojDeSesiones:
    """Reloj de la marca de vencido y del revisor (D8 de MDA-6): fijo, el test lo mueve con `avanzar`."""
    return RelojDeSesiones()


def con_sesion(app, usuario: str = ADMIN, contrasena: str = CONTRASENA_ADMIN) -> TestClient:
    """Cliente que ya inició sesión (D9 de MDA-4b). Por defecto, como el primer usuario de operaciones."""
    cliente = TestClient(app)
    respuesta = cliente.post("/sesiones", json={"usuario": usuario, "contrasena": contrasena})
    assert respuesta.status_code == 201, respuesta.text
    cliente.headers["Authorization"] = f"Bearer {respuesta.json()['token']}"
    return cliente


@pytest.fixture
def cliente(reloj, reloj_sesiones, reloj_vencimientos, monkeypatch) -> TestClient:
    monkeypatch.setenv("MESA_DE_AYUDA_RESPONSABLES", RESPONSABLES)
    monkeypatch.setenv("MESA_DE_AYUDA_MOTIVOS_CIERRE", MOTIVOS_CIERRE)
    return con_sesion(
        create_app(reloj=reloj, reloj_sesiones=reloj_sesiones, reloj_vencimientos=reloj_vencimientos)
    )


@pytest.fixture
def cliente_soporte(cliente, base_sqlite_temporal, reloj, reloj_sesiones, reloj_vencimientos) -> TestClient:
    """Cliente con sesión de un usuario de soporte, sobre la misma base que `cliente`.

    El usuario se guarda directo en la base, sin pasar por la API de usuarios.
    """
    from mesa_de_ayuda.repository import SqlUsuarioRepository, crear_engine
    from mesa_de_ayuda.seguridad import cifrar_contrasena

    SqlUsuarioRepository(crear_engine(base_sqlite_temporal)).add(
        SOPORTE, cifrar_contrasena(CONTRASENA_SOPORTE), "soporte"
    )
    app = create_app(reloj=reloj, reloj_sesiones=reloj_sesiones, reloj_vencimientos=reloj_vencimientos)
    return con_sesion(app, SOPORTE, CONTRASENA_SOPORTE)
