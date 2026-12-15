"""Configuración por variables de entorno. No contiene secretos."""

import os
from dataclasses import dataclass

# Base local de desarrollo cuando no se define DATABASE_URL (D10).
DATABASE_URL_POR_DEFECTO = "sqlite:///./mesa_de_ayuda.db"


@dataclass(frozen=True)
class Settings:
    env: str
    database_url: str


def load_settings() -> Settings:
    return Settings(
        env=os.environ.get("MESA_DE_AYUDA_ENV", "development"),
        database_url=os.environ.get("DATABASE_URL", DATABASE_URL_POR_DEFECTO),
    )
