"""Dependencias de FastAPI que exigen sesión (R3 de MDA-4b)."""

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from mesa_de_ayuda.schemas import UsuarioActual

# auto_error=False: el rechazo lo arma el servicio, con el mismo formato que los demás errores.
_bearer = HTTPBearer(auto_error=False)


def usuario_actual(
    request: Request,
    credenciales: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> UsuarioActual:
    token = credenciales.credentials if credenciales else None
    return request.app.state.usuario_service.usuario_de_sesion(token)
