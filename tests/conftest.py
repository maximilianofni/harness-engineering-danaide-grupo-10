"""Configuración común de tests.

Cada test usa su propia base SQLite en un directorio temporal (constitución:
SQLite para tests). Así cada `create_app()` arranca sin tickets.

Para MDA-2: `reloj` da horas UTC fijas que avanzan un minuto por uso (D3 de
MDA-2) y `cliente` es una app con los responsables sintéticos ana, bruno y carla
y, desde MDA-3, con los motivos de cierre resuelto, duplicado y fuera de alcance.
"""

from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from mesa_de_ayuda.app import create_app

RESPONSABLES = "ana,bruno,carla"
MOTIVOS_CIERRE = "resuelto,duplicado,fuera de alcance"
ADMIN = "sofia"
CONTRASENA_ADMIN = "contrasena-de-prueba-1"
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
def cliente(reloj, monkeypatch) -> TestClient:
    monkeypatch.setenv("MESA_DE_AYUDA_RESPONSABLES", RESPONSABLES)
    monkeypatch.setenv("MESA_DE_AYUDA_MOTIVOS_CIERRE", MOTIVOS_CIERRE)
    return TestClient(create_app(reloj=reloj))
