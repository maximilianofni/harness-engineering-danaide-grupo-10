"""Schemas de entrada y salida de tickets. Contrato D8 (ver plan.md)."""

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


class Ticket(BaseModel):
    id: UUID
    titulo: str
    descripcion: str | None = None
