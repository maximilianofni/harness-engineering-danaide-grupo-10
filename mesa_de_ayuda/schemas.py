"""Schemas de entrada y salida de tickets. Contrato D8 (ver plan.md de MDA-1)."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class TicketCreate(BaseModel):
    titulo: str = Field(min_length=1)
    descripcion: str | None = None

    @field_validator("titulo")
    @classmethod
    def titulo_no_en_blanco(cls, titulo: str) -> str:
        # D9: un título de solo espacios es un título vacío. Se guarda tal como llega.
        if not titulo.strip():
            raise ValueError("El título no puede estar en blanco")
        return titulo


class Asignacion(BaseModel):
    responsable: str
    asignado_en: datetime


class Respuesta(BaseModel):
    contenido: str
    respondido_en: datetime
    editado_en: datetime | None = None


class Ticket(BaseModel):
    id: UUID
    titulo: str
    descripcion: str | None = None
    # MDA-2. El responsable actual es el de la última asignación (D4 de MDA-2).
    responsable: str | None = None
    asignaciones: list[Asignacion] = []
    respuesta: Respuesta | None = None


class AsignacionCreate(BaseModel):
    responsable: str
