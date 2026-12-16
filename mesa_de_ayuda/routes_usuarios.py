"""Rutas HTTP de sesiones y usuarios (MDA-4b)."""

from fastapi import APIRouter, Depends, Request, status

from mesa_de_ayuda.permisos import solo_operaciones
from mesa_de_ayuda.schemas import Sesion, SesionCreate, Usuario, UsuarioCreate
from mesa_de_ayuda.usuarios import UsuarioService

# Iniciar sesión es la única operación que no pide sesión (R3 de MDA-4b).
router = APIRouter()
# Gestionar usuarios es solo de operaciones (R6 y R7 de MDA-4b).
router_gestion = APIRouter(dependencies=[Depends(solo_operaciones)])


def get_usuario_service(request: Request) -> UsuarioService:
    return request.app.state.usuario_service


@router.post("/sesiones", status_code=status.HTTP_201_CREATED, response_model=Sesion)
def iniciar_sesion(data: SesionCreate, request: Request) -> Sesion:
    return get_usuario_service(request).iniciar_sesion(data.usuario, data.contrasena)


@router_gestion.post("/usuarios", status_code=status.HTTP_201_CREATED, response_model=Usuario)
def crear_usuario(data: UsuarioCreate, request: Request) -> Usuario:
    return get_usuario_service(request).crear(data)


@router_gestion.get("/usuarios", response_model=list[Usuario])
def listar_usuarios(request: Request) -> list[Usuario]:
    return get_usuario_service(request).list()


@router_gestion.get("/usuarios/{usuario}", response_model=Usuario)
def obtener_usuario(usuario: str, request: Request) -> Usuario:
    return get_usuario_service(request).get(usuario)


@router_gestion.post("/usuarios/{usuario}/desactivacion", response_model=Usuario)
def desactivar_usuario(usuario: str, request: Request) -> Usuario:
    return get_usuario_service(request).desactivar(usuario)
