"""Configuración por variables de entorno. No contiene secretos."""

import os
from dataclasses import dataclass

# Base local de desarrollo cuando no se define DATABASE_URL (D10 de MDA-1).
DATABASE_URL_POR_DEFECTO = "sqlite:///./mesa_de_ayuda.db"

# Lista fija de prioridades (spec de MDA-4), sin tilde (D1 de MDA-4).
PRIORIDADES = ("critica", "alta", "media", "baja")

# Plazos en horas que fija el spec de MDA-4 (R8). Se usan si la variable de entorno no los define (D2).
PLAZOS_DEL_SPEC = {"critica": 4, "alta": 8, "media": 24, "baja": 72}


@dataclass(frozen=True)
class Settings:
    env: str
    database_url: str
    responsables: tuple[str, ...]
    motivos_cierre: tuple[str, ...]
    plazos_por_defecto: dict[str, int]
    admin_usuario: str | None
    admin_contrasena: str | None
    horas_sesion: int
    minutos_revision_sla: int


def load_settings() -> Settings:
    return Settings(
        env=os.environ.get("MESA_DE_AYUDA_ENV", "development"),
        database_url=os.environ.get("DATABASE_URL", DATABASE_URL_POR_DEFECTO),
        responsables=_leer_lista(os.environ.get("MESA_DE_AYUDA_RESPONSABLES", "")),
        # Lista de motivos de cierre (D1 de MDA-3).
        motivos_cierre=_leer_lista(os.environ.get("MESA_DE_AYUDA_MOTIVOS_CIERRE", "")),
        # Plazos por defecto de cada prioridad (D2 de MDA-4).
        plazos_por_defecto=_leer_plazos(os.environ.get("MESA_DE_AYUDA_PLAZOS_POR_DEFECTO", "")),
        # Primer usuario de operaciones (D4 de MDA-4b). Solo se usa si no hay usuarios.
        admin_usuario=os.environ.get("MESA_DE_AYUDA_ADMIN_USUARIO"),
        admin_contrasena=os.environ.get("MESA_DE_AYUDA_ADMIN_CONTRASENA"),
        # Duración de la sesión en horas (D7 de MDA-4b, decisión del 2026-12-16).
        horas_sesion=int(os.environ.get("MESA_DE_AYUDA_HORAS_SESION", "12")),
        # Cada cuántos minutos se revisan los vencidos (D5 de MDA-6, decisión del 2026-12-16).
        minutos_revision_sla=_leer_minutos(os.environ.get("MESA_DE_AYUDA_MINUTOS_REVISION_SLA", "5")),
    )


def _leer_lista(valor: str) -> tuple[str, ...]:
    # Lista separada por comas (D1 de MDA-2). Se ignoran espacios y elementos vacíos.
    return tuple(nombre.strip() for nombre in valor.split(",") if nombre.strip())


def _leer_plazos(valor: str) -> dict[str, int]:
    # Formato `critica=4,alta=8`. Las prioridades que no figuran toman el plazo del spec.
    plazos = dict(PLAZOS_DEL_SPEC)
    for entrada in _leer_lista(valor):
        prioridad, separador, horas = (parte.strip() for parte in entrada.partition("="))
        if not separador or prioridad not in PRIORIDADES or not horas.isdigit() or int(horas) <= 0:
            raise ValueError(f"Plazo inválido en MESA_DE_AYUDA_PLAZOS_POR_DEFECTO: {entrada!r}")
        plazos[prioridad] = int(horas)
    return plazos


def _leer_minutos(valor: str) -> int:
    # Entero mayor que cero (D5 de MDA-6). Otro valor impide arrancar.
    if not valor.strip().isdigit() or int(valor) <= 0:
        raise ValueError(f"Valor inválido en MESA_DE_AYUDA_MINUTOS_REVISION_SLA: {valor!r}")
    return int(valor)
