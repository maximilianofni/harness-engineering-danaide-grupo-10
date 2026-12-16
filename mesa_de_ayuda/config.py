"""Configuración por variables de entorno. No contiene secretos."""

import os
from dataclasses import dataclass

# Base local de desarrollo cuando no se define DATABASE_URL (D10 de MDA-1).
DATABASE_URL_POR_DEFECTO = "sqlite:///./mesa_de_ayuda.db"


@dataclass(frozen=True)
class Settings:
    env: str
    database_url: str
    responsables: tuple[str, ...]
    motivos_cierre: tuple[str, ...]


def load_settings() -> Settings:
    return Settings(
        env=os.environ.get("MESA_DE_AYUDA_ENV", "development"),
        database_url=os.environ.get("DATABASE_URL", DATABASE_URL_POR_DEFECTO),
        responsables=_leer_lista(os.environ.get("MESA_DE_AYUDA_RESPONSABLES", "")),
        # Lista de motivos de cierre (D1 de MDA-3).
        motivos_cierre=_leer_lista(os.environ.get("MESA_DE_AYUDA_MOTIVOS_CIERRE", "")),
    )


def _leer_lista(valor: str) -> tuple[str, ...]:
    # Lista separada por comas (D1 de MDA-2). Se ignoran espacios y elementos vacíos.
    return tuple(nombre.strip() for nombre in valor.split(",") if nombre.strip())
