"""Repositorio de tickets en base de datos (D1 de MDA-1, desde T9).

PostgreSQL en ejecución y SQLite en tests. La URL de la base entra por la
variable de entorno DATABASE_URL.
"""

# El método `list` taparía al tipo `list` en las anotaciones de la clase.
from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    MetaData,
    Table,
    Text,
    Uuid,
    create_engine,
    delete,
    insert,
    select,
    update,
)
from sqlalchemy.engine import Engine
from sqlalchemy.exc import IntegrityError

metadata = MetaData()


class UsuarioDuplicado(Exception):
    """El nombre de usuario ya existe."""


class RespuestaDuplicada(Exception):
    """El ticket ya tiene respuesta."""


class CierreDuplicado(Exception):
    """El ticket ya está cerrado."""


class EscalamientoDuplicado(Exception):
    """Otro pedido escaló el ticket desde el mismo nivel."""

tickets = Table(
    "tickets",
    metadata,
    # `orden` fija el orden de creación del listado (D7 de MDA-1).
    Column("orden", Integer, primary_key=True, autoincrement=True),
    Column("id", Uuid, nullable=False, unique=True),
    Column("titulo", Text, nullable=False),
    Column("descripcion", Text, nullable=True),
)

# MDA-2. Tablas nuevas: la tabla `tickets` no cambia, así que no hacen falta migraciones.
asignaciones = Table(
    "asignaciones",
    metadata,
    # `orden` fija el orden del historial de asignaciones.
    Column("orden", Integer, primary_key=True, autoincrement=True),
    Column("ticket_id", Uuid, ForeignKey("tickets.id"), nullable=False, index=True),
    Column("responsable", Text, nullable=False),
    Column("asignado_en", DateTime(timezone=True), nullable=False),
)

respuestas = Table(
    "respuestas",
    metadata,
    # El ID del ticket es la clave: una sola respuesta por ticket (D10 de MDA-2).
    Column("ticket_id", Uuid, ForeignKey("tickets.id"), primary_key=True),
    Column("contenido", Text, nullable=False),
    Column("respondido_en", DateTime(timezone=True), nullable=False),
    Column("editado_en", DateTime(timezone=True), nullable=True),
)

# MDA-3. Tabla nueva: las tablas anteriores no cambian, así que no hacen falta migraciones.
cierres = Table(
    "cierres",
    metadata,
    # El ID del ticket es la clave: un solo cierre por ticket (D8 de MDA-3).
    Column("ticket_id", Uuid, ForeignKey("tickets.id"), primary_key=True),
    Column("motivo", Text, nullable=False),
    Column("comentario", Text, nullable=True),
    Column("cerrado_en", DateTime(timezone=True), nullable=False),
)


def crear_engine(database_url: str) -> Engine:
    engine = create_engine(database_url)
    # Crea las tablas que falten (D10 de MDA-1). No hay migraciones todavía.
    metadata.create_all(engine)
    return engine


# MDA-4. Tablas nuevas: las tablas anteriores no cambian, así que no hacen falta migraciones.
slas = Table(
    "slas",
    metadata,
    # Prioridad, creación y vencimiento de cada ticket. El vencimiento se guarda (D4 de MDA-4).
    Column("ticket_id", Uuid, ForeignKey("tickets.id"), primary_key=True),
    Column("prioridad", Text, nullable=False),
    Column("creado_en", DateTime(timezone=True), nullable=False),
    Column("vence_en", DateTime(timezone=True), nullable=False),
)

plazos = Table(
    "plazos",
    metadata,
    # Plazos modificados en el apartado de configuración (D3 de MDA-4).
    Column("prioridad", Text, primary_key=True),
    Column("horas", Integer, nullable=False),
)


# MDA-4b. Tablas nuevas: las tablas anteriores no cambian, así que no hacen falta migraciones.
usuarios = Table(
    "usuarios",
    metadata,
    Column("usuario", Text, primary_key=True),
    # Solo la contraseña cifrada (D1 de MDA-4b). Nunca la contraseña.
    Column("contrasena_cifrada", Text, nullable=False),
    Column("rol", Text, nullable=False),
    # Los usuarios se desactivan, no se borran (decisión del 2026-12-16).
    Column("activo", Boolean, nullable=False),
)

sesiones = Table(
    "sesiones",
    metadata,
    # Solo el hash del token (D2 de MDA-4b).
    Column("token_hash", Text, primary_key=True),
    Column("usuario", Text, ForeignKey("usuarios.usuario"), nullable=False, index=True),
    Column("vence_en", DateTime(timezone=True), nullable=False),
)


# MDA-5. Tabla nueva: las tablas anteriores no cambian, así que no hacen falta migraciones.
escalamientos = Table(
    "escalamientos",
    metadata,
    # `numero` es el orden del escalamiento dentro del ticket. La clave (ticket, número)
    # impide dos escalamientos desde el mismo nivel por una carrera (D7 de MDA-5).
    Column("ticket_id", Uuid, ForeignKey("tickets.id"), primary_key=True),
    Column("numero", Integer, primary_key=True, autoincrement=False),
    Column("nivel_anterior", Integer, nullable=False),
    Column("nivel_nuevo", Integer, nullable=False),
    Column("motivo", Text, nullable=False),
    Column("escalado_en", DateTime(timezone=True), nullable=False),
    # En null solo para el escalamiento automático de MDA-6 (D8 de MDA-5).
    Column("usuario", Text, nullable=True),
)


class SqlUsuarioRepository:
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def hay_usuarios(self) -> bool:
        with self._engine.connect() as conn:
            return conn.execute(select(usuarios.c.usuario).limit(1)).first() is not None

    def get(self, usuario: str) -> dict | None:
        with self._engine.connect() as conn:
            fila = conn.execute(select(usuarios).where(usuarios.c.usuario == usuario)).mappings().first()
            return dict(fila) if fila else None

    def add_sesion(self, token_hash: str, usuario: str, vence_en: datetime) -> None:
        with self._engine.begin() as conn:
            conn.execute(insert(sesiones).values(token_hash=token_hash, usuario=usuario, vence_en=vence_en))

    def get_sesion(self, token_hash: str) -> dict | None:
        """Sesión con los datos de su usuario: nombre, rol, si está activo y vencimiento."""
        consulta = (
            select(sesiones.c.vence_en, usuarios.c.usuario, usuarios.c.rol, usuarios.c.activo)
            .join(usuarios, usuarios.c.usuario == sesiones.c.usuario)
            .where(sesiones.c.token_hash == token_hash)
        )
        with self._engine.connect() as conn:
            fila = conn.execute(consulta).mappings().first()
            return {**fila, "vence_en": _utc(fila["vence_en"])} if fila else None

    def add(self, usuario: str, contrasena_cifrada: str, rol: str) -> None:
        try:
            with self._engine.begin() as conn:
                conn.execute(
                    insert(usuarios).values(
                        usuario=usuario, contrasena_cifrada=contrasena_cifrada, rol=rol, activo=True
                    )
                )
        except IntegrityError as error:
            # El nombre de usuario es la clave de la tabla.
            raise UsuarioDuplicado() from error

    def desactivar(self, usuario: str) -> None:
        # Se marca como desactivado: el usuario no se borra (decisión del 2026-12-16).
        with self._engine.begin() as conn:
            conn.execute(update(usuarios).where(usuarios.c.usuario == usuario).values(activo=False))

    def contar_activos(self, rol: str) -> int:
        consulta = select(usuarios.c.usuario).where(usuarios.c.rol == rol, usuarios.c.activo.is_(True))
        with self._engine.connect() as conn:
            return len(conn.execute(consulta).all())

    def list(self) -> list[dict]:
        consulta = select(usuarios.c.usuario, usuarios.c.rol, usuarios.c.activo).order_by(usuarios.c.usuario)
        with self._engine.connect() as conn:
            return [dict(fila) for fila in conn.execute(consulta).mappings()]


class SqlTicketRepository:
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def add(
        self,
        ticket_id: UUID,
        titulo: str,
        descripcion: str | None,
        prioridad: str,
        creado_en: datetime,
        vence_en: datetime,
    ) -> None:
        # El ticket y su prioridad se guardan en la misma transacción (D9 de MDA-4).
        with self._engine.begin() as conn:
            conn.execute(insert(tickets).values(id=ticket_id, titulo=titulo, descripcion=descripcion))
            conn.execute(
                insert(slas).values(ticket_id=ticket_id, prioridad=prioridad, creado_en=creado_en, vence_en=vence_en)
            )

    def add_asignacion(self, ticket_id: UUID, responsable: str, asignado_en: datetime) -> None:
        with self._engine.begin() as conn:
            conn.execute(
                insert(asignaciones).values(ticket_id=ticket_id, responsable=responsable, asignado_en=asignado_en)
            )

    def add_respuesta(self, ticket_id: UUID, contenido: str, respondido_en: datetime) -> None:
        try:
            with self._engine.begin() as conn:
                conn.execute(
                    insert(respuestas).values(ticket_id=ticket_id, contenido=contenido, respondido_en=respondido_en)
                )
        except IntegrityError as error:
            # La clave de `respuestas` es el ID del ticket (D10 de MDA-2).
            raise RespuestaDuplicada() from error

    def update_respuesta(self, ticket_id: UUID, contenido: str, editado_en: datetime) -> None:
        # Se guarda solo la hora de la última edición (decisión del 2026-12-11).
        with self._engine.begin() as conn:
            conn.execute(
                update(respuestas)
                .where(respuestas.c.ticket_id == ticket_id)
                .values(contenido=contenido, editado_en=editado_en)
            )

    def add_cierre(self, ticket_id: UUID, motivo: str, comentario: str | None, cerrado_en: datetime) -> None:
        try:
            with self._engine.begin() as conn:
                conn.execute(
                    insert(cierres).values(
                        ticket_id=ticket_id, motivo=motivo, comentario=comentario, cerrado_en=cerrado_en
                    )
                )
        except IntegrityError as error:
            # La clave de `cierres` es el ID del ticket (D8 de MDA-3).
            raise CierreDuplicado() from error

    def add_escalamiento(
        self,
        ticket_id: UUID,
        numero: int,
        nivel_anterior: int,
        nivel_nuevo: int,
        motivo: str,
        escalado_en: datetime,
        usuario: str | None,
    ) -> None:
        try:
            with self._engine.begin() as conn:
                conn.execute(
                    insert(escalamientos).values(
                        ticket_id=ticket_id,
                        numero=numero,
                        nivel_anterior=nivel_anterior,
                        nivel_nuevo=nivel_nuevo,
                        motivo=motivo,
                        escalado_en=escalado_en,
                        usuario=usuario,
                    )
                )
        except IntegrityError as error:
            # La clave de `escalamientos` es (ticket, número de orden) (D7 de MDA-5).
            raise EscalamientoDuplicado() from error

    def update_prioridad(self, ticket_id: UUID, prioridad: str, vence_en: datetime) -> None:
        with self._engine.begin() as conn:
            conn.execute(update(slas).where(slas.c.ticket_id == ticket_id).values(prioridad=prioridad, vence_en=vence_en))

    def set_plazo(self, prioridad: str, horas: int) -> None:
        # Reemplaza el plazo guardado de la prioridad, si lo había (D3 de MDA-4).
        with self._engine.begin() as conn:
            conn.execute(delete(plazos).where(plazos.c.prioridad == prioridad))
            conn.execute(insert(plazos).values(prioridad=prioridad, horas=horas))

    def get_plazos(self) -> dict[str, int]:
        with self._engine.connect() as conn:
            return {fila["prioridad"]: fila["horas"] for fila in conn.execute(select(plazos)).mappings()}

    def get(self, ticket_id: UUID) -> dict | None:
        with self._engine.connect() as conn:
            fila = conn.execute(_seleccionar_tickets().where(tickets.c.id == ticket_id)).mappings().first()
            if fila is None:
                return None
            return self._completar(conn, [dict(fila)])[0]

    def list(self) -> list[dict]:
        with self._engine.connect() as conn:
            filas = conn.execute(_seleccionar_tickets().order_by(tickets.c.orden)).mappings().all()
            return self._completar(conn, [dict(fila) for fila in filas])

    def _completar(self, conn, filas: list[dict]) -> list[dict]:
        """Agrega a cada ticket sus asignaciones, su respuesta, su cierre, su SLA y sus escalamientos."""
        ids = [fila["id"] for fila in filas]
        if not ids:
            return filas

        historial: dict[UUID, list[dict]] = {ticket_id: [] for ticket_id in ids}
        consulta = (
            select(asignaciones.c.ticket_id, asignaciones.c.responsable, asignaciones.c.asignado_en)
            .where(asignaciones.c.ticket_id.in_(ids))
            .order_by(asignaciones.c.orden)
        )
        for asignacion in conn.execute(consulta).mappings():
            historial[asignacion["ticket_id"]].append(
                {"responsable": asignacion["responsable"], "asignado_en": _utc(asignacion["asignado_en"])}
            )

        respuesta_de: dict[UUID, dict] = {}
        consulta = select(respuestas).where(respuestas.c.ticket_id.in_(ids))
        for respuesta in conn.execute(consulta).mappings():
            respuesta_de[respuesta["ticket_id"]] = {
                "contenido": respuesta["contenido"],
                "respondido_en": _utc(respuesta["respondido_en"]),
                "editado_en": _utc(respuesta["editado_en"]),
            }

        cierre_de: dict[UUID, dict] = {}
        consulta = select(cierres).where(cierres.c.ticket_id.in_(ids))
        for cierre in conn.execute(consulta).mappings():
            cierre_de[cierre["ticket_id"]] = {
                "motivo": cierre["motivo"],
                "comentario": cierre["comentario"],
                "cerrado_en": _utc(cierre["cerrado_en"]),
            }

        sla_de: dict[UUID, dict] = {}
        consulta = select(slas).where(slas.c.ticket_id.in_(ids))
        for sla in conn.execute(consulta).mappings():
            sla_de[sla["ticket_id"]] = {
                "prioridad": sla["prioridad"],
                "creado_en": _utc(sla["creado_en"]),
                "vence_en": _utc(sla["vence_en"]),
            }

        escalamientos_de: dict[UUID, list[dict]] = {ticket_id: [] for ticket_id in ids}
        consulta = (
            select(escalamientos)
            .where(escalamientos.c.ticket_id.in_(ids))
            .order_by(escalamientos.c.ticket_id, escalamientos.c.numero)
        )
        for escalamiento in conn.execute(consulta).mappings():
            escalamientos_de[escalamiento["ticket_id"]].append(
                {
                    "nivel_anterior": escalamiento["nivel_anterior"],
                    "nivel_nuevo": escalamiento["nivel_nuevo"],
                    "motivo": escalamiento["motivo"],
                    "escalado_en": _utc(escalamiento["escalado_en"]),
                    "usuario": escalamiento["usuario"],
                }
            )

        for fila in filas:
            # Un ticket anterior a MDA-4 no tiene SLA: sus datos quedan en null (D8 de MDA-4).
            fila.update(sla_de.get(fila["id"], {}))
            fila["escalamientos"] = escalamientos_de[fila["id"]]
            fila["asignaciones"] = historial[fila["id"]]
            fila["respuesta"] = respuesta_de.get(fila["id"])
            fila["cierre"] = cierre_de.get(fila["id"])
        return filas


def _seleccionar_tickets():
    return select(tickets.c.id, tickets.c.titulo, tickets.c.descripcion)


def _utc(momento: datetime | None) -> datetime | None:
    # SQLite no guarda la zona horaria: las horas se guardan en UTC (D3 de MDA-2).
    if momento is None or momento.tzinfo is not None:
        return momento
    return momento.replace(tzinfo=timezone.utc)
