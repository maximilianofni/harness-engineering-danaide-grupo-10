"""Reglas de negocio de usuarios y sesiones (MDA-4b)."""

import re
from collections.abc import Callable
from datetime import datetime

from mesa_de_ayuda.repository import SqlUsuarioRepository
from mesa_de_ayuda.seguridad import cifrar_contrasena

# Lista fija de roles (spec de MDA-4b).
ROLES = ("soporte", "operaciones")
LARGO_MINIMO_CONTRASENA = 12
# D5 de MDA-4b: de 3 a 50 caracteres, minúsculas, números, punto, guion y guion bajo.
FORMATO_USUARIO = re.compile(r"[a-z0-9._-]{3,50}")


class UsuarioService:
    def __init__(
        self,
        repository: SqlUsuarioRepository,
        horas_sesion: int,
        reloj: Callable[[], datetime],
    ) -> None:
        self._repository = repository
        self._horas_sesion = horas_sesion
        self._reloj = reloj

    def asegurar_primer_usuario(self, usuario: str | None, contrasena: str | None) -> None:
        # Solo si no hay ningún usuario (R16 y D4 de MDA-4b).
        if self._repository.hay_usuarios():
            return
        if not usuario or not contrasena:
            raise ValueError(
                "No hay usuarios: definí MESA_DE_AYUDA_ADMIN_USUARIO y MESA_DE_AYUDA_ADMIN_CONTRASENA"
            )
        _validar_nombre(usuario)
        _validar_contrasena(contrasena)
        self._repository.add(usuario, cifrar_contrasena(contrasena), "operaciones")


def _validar_nombre(usuario: str) -> None:
    if not FORMATO_USUARIO.fullmatch(usuario):
        raise ValueError("El nombre de usuario debe tener de 3 a 50 minúsculas, números, punto, guion o guion bajo")


def _validar_contrasena(contrasena: str) -> None:
    if len(contrasena) < LARGO_MINIMO_CONTRASENA:
        raise ValueError(f"La contraseña debe tener al menos {LARGO_MINIMO_CONTRASENA} caracteres")
