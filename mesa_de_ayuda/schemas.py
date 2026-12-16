"""Schemas de entrada y salida de tickets. Contrato D8 (ver plan.md de MDA-1)."""

from datetime import datetime
from uuid import UUID

from typing import Literal

from pydantic import BaseModel, Field, field_validator


# Lista fija de prioridades, sin tilde (D1 de MDA-4).
Prioridad = Literal["critica", "alta", "media", "baja"]


class TicketCreate(BaseModel):
    titulo: str = Field(min_length=1)
    descripcion: str | None = None
    # MDA-4. La prioridad es obligatoria (decisión del 2026-12-16).
    prioridad: Prioridad

    @field_validator("titulo")
    @classmethod
    def titulo_no_en_blanco(cls, titulo: str) -> str:
        # D9: un título de solo espacios es un título vacío. Se guarda tal como llega.
        if not titulo.strip():
            raise ValueError("El título no puede estar en blanco")
        return titulo


class SesionCreate(BaseModel):
    usuario: str
    contrasena: str


class Sesion(BaseModel):
    token: str
    vence_en: datetime
    usuario: str
    rol: str


# Lista fija de roles (spec de MDA-4b).
Rol = Literal["soporte", "operaciones"]


class UsuarioCreate(BaseModel):
    # D5 de MDA-4b: de 3 a 50 minúsculas, números, punto, guion o guion bajo.
    usuario: str = Field(pattern=r"^[a-z0-9._-]{3,50}$")
    # Al menos 12 caracteres (decisión del 2026-12-16).
    contrasena: str = Field(min_length=12)
    rol: Rol


class Usuario(BaseModel):
    """Usuario en las respuestas de la API. Nunca incluye la contraseña (R11 de MDA-4b)."""

    usuario: str
    rol: Rol
    activo: bool


class UsuarioActual(BaseModel):
    usuario: str
    rol: str


class Asignacion(BaseModel):
    responsable: str
    asignado_en: datetime


class Respuesta(BaseModel):
    contenido: str
    respondido_en: datetime
    editado_en: datetime | None = None


class Cierre(BaseModel):
    motivo: str
    comentario: str | None = None
    cerrado_en: datetime


class Escalamiento(BaseModel):
    nivel_anterior: int
    nivel_nuevo: int
    motivo: str
    escalado_en: datetime
    # En null solo para el escalamiento automático de MDA-6 (D8 de MDA-5).
    usuario: str | None = None


class Ticket(BaseModel):
    id: UUID
    titulo: str
    descripcion: str | None = None
    # MDA-2. El responsable actual es el de la última asignación (D4 de MDA-2).
    responsable: str | None = None
    asignaciones: list[Asignacion] = []
    respuesta: Respuesta | None = None
    # MDA-3. El estado se deduce del cierre (D4 de MDA-3).
    estado: Literal["abierto", "cerrado"] = "abierto"
    cierre: Cierre | None = None
    # MDA-4. En null solo para tickets anteriores a MDA-4 (D8 de MDA-4).
    prioridad: Prioridad | None = None
    creado_en: datetime | None = None
    vence_en: datetime | None = None
    # MDA-5. El nivel se deduce del último escalamiento; sin escalamientos es 1 (D1 de MDA-5).
    nivel: int = 1
    escalamientos: list[Escalamiento] = []
    # MDA-6. Se deduce del vencimiento y la respuesta (D1 de MDA-6).
    vencido: bool = False


class AsignacionCreate(BaseModel):
    responsable: str


class PlazoUpdate(BaseModel):
    # D5 de MDA-4: entero mayor que cero, sin conversiones (ni texto, ni decimales, ni booleanos).
    horas: int = Field(gt=0, strict=True)


class PrioridadUpdate(BaseModel):
    prioridad: Prioridad


class CierreCreate(BaseModel):
    motivo: str
    # D3 de MDA-3: hasta 2000 caracteres.
    comentario: str | None = Field(default=None, max_length=2000)

    @field_validator("comentario")
    @classmethod
    def comentario_en_blanco_es_sin_comentario(cls, comentario: str | None) -> str | None:
        # D3 de MDA-3: un comentario vacío o de solo espacios se guarda como null.
        if comentario is None or not comentario.strip():
            return None
        return comentario


class EscalamientoCreate(BaseModel):
    # D2 de MDA-5: el nivel de destino, no "subir" o "bajar".
    # D3 de MDA-5: entero de 1 a 3, sin conversiones (ni texto, ni decimales, ni booleanos).
    nivel: int = Field(ge=1, le=3, strict=True)
    # D4 de MDA-5: obligatorio y hasta 2000 caracteres.
    motivo: str = Field(max_length=2000)

    @field_validator("motivo")
    @classmethod
    def motivo_no_en_blanco(cls, motivo: str) -> str:
        # D4 de MDA-5: un motivo vacío o de solo espacios es sin motivo (R7 de MDA-5).
        if not motivo.strip():
            raise ValueError("El motivo no puede estar vacío")
        return motivo


class RespuestaCreate(BaseModel):
    contenido: str

    @field_validator("contenido")
    @classmethod
    def contenido_no_en_blanco(cls, contenido: str) -> str:
        # Igual que el título (D9 de MDA-1): vacío o de solo espacios es sin contenido.
        if not contenido.strip():
            raise ValueError("La respuesta no puede estar vacía")
        return contenido
