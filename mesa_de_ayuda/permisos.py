"""Dependencias de FastAPI que exigen sesión y rol (R3 a R7 de MDA-4b)."""

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from mesa_de_ayuda.schemas import UsuarioActual
from mesa_de_ayuda.service import PermisoDenegado

# auto_error=False: el rechazo lo arma el servicio, con el mismo formato que los demás errores.
_bearer = HTTPBearer(auto_error=False)


def usuario_actual(
    request: Request,
    credenciales: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> UsuarioActual:
    token = credenciales.credentials if credenciales else None
    return request.app.state.usuario_service.usuario_de_sesion(token)


def solo_operaciones(usuario: UsuarioActual = Depends(usuario_actual)) -> UsuarioActual:
    # Modificar plazos y gestionar usuarios es solo de operaciones (R6 y R7 de MDA-4b).
    if usuario.rol != "operaciones":
        raise PermisoDenegado()
    return usuario
