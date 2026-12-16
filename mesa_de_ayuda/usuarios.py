"""Reglas de negocio de usuarios y sesiones (MDA-4b)."""

import re
from collections.abc import Callable
from datetime import datetime, timedelta

from mesa_de_ayuda.repository import SqlUsuarioRepository, UsuarioDuplicado
from mesa_de_ayuda.schemas import Sesion, Usuario, UsuarioActual, UsuarioCreate
from mesa_de_ayuda.seguridad import cifrar_contrasena, hash_de_token, nuevo_token, verificar_contrasena
from mesa_de_ayuda.service import CredencialesInvalidas, ErrorDeNegocio, OperacionNoPermitida, SesionInvalida


class UsuarioNoEncontrado(ErrorDeNegocio):
    status_code = 404

    def __init__(self) -> None:
        super().__init__("Usuario no encontrado")

# Lista fija de roles (spec de MDA-4b).
ROLES = ("soporte", "operaciones")
LARGO_MINIMO_CONTRASENA = 12
# Cifrado de relleno: con un usuario inexistente se verifica igual, para tardar lo mismo.
_CIFRADO_DE_RELLENO = cifrar_contrasena("relleno-que-nunca-coincide")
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

    def iniciar_sesion(self, usuario: str, contrasena: str) -> Sesion:
        guardado = self._repository.get(usuario)
        cifrada = guardado["contrasena_cifrada"] if guardado else _CIFRADO_DE_RELLENO
        valida = verificar_contrasena(contrasena, cifrada)
        # El mismo rechazo para todos los casos (R2 de MDA-4b).
        if guardado is None or not valida or not guardado["activo"]:
            raise CredencialesInvalidas()
        token = nuevo_token()
        # La sesión vence a las horas configuradas y no se renueva (D7 y D10 de MDA-4b).
        vence_en = self._reloj() + timedelta(hours=self._horas_sesion)
        self._repository.add_sesion(hash_de_token(token), usuario, vence_en)
        return Sesion(token=token, vence_en=vence_en, usuario=usuario, rol=guardado["rol"])

    def usuario_de_sesion(self, token: str | None) -> UsuarioActual:
        sesion = self._repository.get_sesion(hash_de_token(token)) if token else None
        # La sesión existe, no venció y su usuario sigue activo (D3 de MDA-4b).
        if sesion is None or sesion["vence_en"] <= self._reloj() or not sesion["activo"]:
            raise SesionInvalida()
        return UsuarioActual(usuario=sesion["usuario"], rol=sesion["rol"])

    def crear(self, data: UsuarioCreate) -> Usuario:
        try:
            self._repository.add(data.usuario, cifrar_contrasena(data.contrasena), data.rol)
        except UsuarioDuplicado:
            # El nombre de usuario no se repite (R9 de MDA-4b).
            raise OperacionNoPermitida("El nombre de usuario ya existe") from None
        return self.get(data.usuario)

    def desactivar(self, usuario: str) -> Usuario:
        actual = self.get(usuario)
        if not actual.activo:
            raise OperacionNoPermitida("El usuario ya está desactivado")
        # Siempre queda al menos un usuario de operaciones activo (R13 de MDA-4b).
        if actual.rol == "operaciones" and self._repository.contar_activos("operaciones") <= 1:
            raise OperacionNoPermitida("Es el último usuario de operaciones activo: no se puede desactivar")
        # Sus sesiones abiertas dejan de valer, porque cada solicitud comprueba que siga activo (R4 y D3).
        self._repository.desactivar(usuario)
        return self.get(usuario)

    def list(self) -> list[Usuario]:
        return [Usuario(**fila) for fila in self._repository.list()]

    def get(self, usuario: str) -> Usuario:
        guardado = self._repository.get(usuario)
        if guardado is None:
            raise UsuarioNoEncontrado()
        return Usuario(usuario=guardado["usuario"], rol=guardado["rol"], activo=guardado["activo"])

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
