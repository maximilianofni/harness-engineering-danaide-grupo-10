"""Rutas HTTP de sesiones y usuarios (MDA-4b)."""

from fastapi import APIRouter, Request, status

from mesa_de_ayuda.schemas import Sesion, SesionCreate
from mesa_de_ayuda.usuarios import UsuarioService

router = APIRouter()


def get_usuario_service(request: Request) -> UsuarioService:
    return request.app.state.usuario_service


@router.post("/sesiones", status_code=status.HTTP_201_CREATED, response_model=Sesion)
def iniciar_sesion(data: SesionCreate, request: Request) -> Sesion:
    return get_usuario_service(request).iniciar_sesion(data.usuario, data.contrasena)
