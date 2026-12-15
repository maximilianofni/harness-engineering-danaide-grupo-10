"""Configuración común de tests.

Cada test usa su propia base SQLite en un directorio temporal (constitución:
SQLite para tests). Así cada `create_app()` arranca sin tickets.
"""

import pytest


@pytest.fixture(autouse=True)
def base_sqlite_temporal(tmp_path, monkeypatch):
    url = f"sqlite:///{(tmp_path / 'mesa_de_ayuda.db').as_posix()}"
    monkeypatch.setenv("DATABASE_URL", url)
    return url
