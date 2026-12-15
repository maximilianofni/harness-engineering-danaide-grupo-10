"""Repositorio de tickets en base de datos (D1, desde T9).

PostgreSQL en ejecución y SQLite en tests. La URL de la base entra por la
variable de entorno DATABASE_URL.
"""

from uuid import UUID

from sqlalchemy import Column, Integer, MetaData, Table, Text, Uuid, create_engine, insert, select
from sqlalchemy.engine import Engine

metadata = MetaData()

tickets = Table(
    "tickets",
    metadata,
    # `orden` fija el orden de creación del listado (D7).
    Column("orden", Integer, primary_key=True, autoincrement=True),
    Column("id", Uuid, nullable=False, unique=True),
    Column("titulo", Text, nullable=False),
    Column("descripcion", Text, nullable=True),
)


def crear_engine(database_url: str) -> Engine:
    engine = create_engine(database_url)
    # Crea las tablas que falten (D10). No hay migraciones todavía.
    metadata.create_all(engine)
    return engine


class SqlTicketRepository:
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def add(self, ticket: dict) -> dict:
        with self._engine.begin() as conn:
            conn.execute(insert(tickets).values(**ticket))
        return ticket

    def get(self, ticket_id: UUID) -> dict | None:
        with self._engine.connect() as conn:
            fila = conn.execute(_seleccionar().where(tickets.c.id == ticket_id)).mappings().first()
        return dict(fila) if fila else None

    def list(self) -> list[dict]:
        with self._engine.connect() as conn:
            filas = conn.execute(_seleccionar().order_by(tickets.c.orden)).mappings().all()
        return [dict(fila) for fila in filas]


def _seleccionar():
    return select(tickets.c.id, tickets.c.titulo, tickets.c.descripcion)
