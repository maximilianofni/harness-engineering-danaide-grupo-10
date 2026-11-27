# Tareas — Fase 1 · MDA-1 Crear y consultar tickets

Estas tareas implementan [plan.md](plan.md), que a su vez implementa [spec.md](spec.md). Están en orden de dependencia, y cada una debería llevar entre 20 y 30 minutos como máximo.

**Convenciones**
- **Primero el test.** En las tareas que cubren un CA, primero se escribe el test del CA, se lo ve fallar y después se implementa (principio 4).
- **Comando de tests.** Salvo que se indique otra cosa, los tests se corren con `docker compose run --rm api pytest`.
- **Columna "Cubre".** Indica los RF/RNF de la spec y, entre paréntesis, la decisión del plan (D#) o el principio de la constitución que aplica.

**Prerrequisito, a cargo del desarrollador:** el repositorio git ya está inicializado con la rama `main`.

---

## Bloque A — Esqueleto y entorno

- [ ] **T01 · Estructura de carpetas**
  - **Cubre:** principio 3
  - **Qué:** crear `app/` con `domain/`, `db/` y `api/`, y `tests/` con `domain/` y `api/`, cada carpeta con su `__init__.py`. Crear `.gitignore` (que excluya `.env`, `__pycache__/`, `.pytest_cache/`) y `.dockerignore` (que excluya `.git`, `.env`, `__pycache__/`).
  - **Hecho cuando:** el árbol de carpetas coincide con la sección 3 del plan y `.gitignore` contiene `.env`.

- [ ] **T02 · Dependencias fijadas**
  - **Cubre:** principio 1
  - **Qué:**
    - `requirements.txt` con `fastapi`, `uvicorn`, `sqlalchemy`, `psycopg[binary]` y `alembic`;
    - `requirements-dev.txt`, que incluye `-r requirements.txt` y suma `pytest` y `httpx`.

    Todas las versiones van fijadas con `==`.
  - **Hecho cuando:** ningún paquete queda sin versión fijada y no hay paquetes fuera de la lista de la sección 2 del plan.

- [ ] **T03 · Dockerfile multi-stage**
  - **Cubre:** RNF-6 (D16)
  - **Qué:** escribir las etapas `base`, `development`, `test` y `production`, en ese orden, según la sección 9 del plan.
  - **Hecho cuando:**
    - `docker build --target development .`, `docker build --target test .` y `docker build -t mesa-ayuda .` terminan sin error;
    - `docker run --rm mesa-ayuda python -c "import pytest"` falla.

- [ ] **T04 · Configuración y `.env.example`**
  - **Cubre:** principio 9 (D14)
  - **Qué:**
    - `.env.example` con `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `DATABASE_URL` y `TEST_DATABASE_URL`, todos con valores de desarrollo local;
    - `app/config.py`, que lee esas variables con `os.environ`.
  - **Hecho cuando:** un test unitario verifica que, si falta `DATABASE_URL`, se lanza un error con un mensaje claro en español.

- [ ] **T05 · Servicio `db` en Compose**
  - **Cubre:** RNF-1, RNF-6
  - **Qué:**
    - En `docker-compose.yml`, definir el servicio `db` (`postgres:16`) con el volumen `pgdata` y un healthcheck con `pg_isready`.
    - Configurar `env_file` para que cargue `.env.example` y, si existe, `.env` (`required: false`).
    - Crear `docker/initdb/01-create-test-db.sql`, que crea la base de test.
  - **Hecho cuando:**
    - `docker compose up -d db` deja el servicio en estado `healthy`;
    - `docker compose exec db psql -U <usuario> -l` muestra la base de desarrollo y la de test.

- [ ] **T06 · App mínima y servicio `api`**
  - **Cubre:** RF-6.2 (D17), RNF-6
  - **Qué:**
    - En `app/main.py`, crear `create_app(database_url)` con `FastAPI(redirect_slashes=False)` y exponer `app = create_app(config.DATABASE_URL)`.
    - En Compose, agregar el servicio `api` (target `development`, monta `./:/app`, uvicorn con `--reload`, puerto 8000).
  - **Hecho cuando:** con `docker compose up`, `GET http://localhost:8000/docs` responde 200.

---

## Bloque B — Base de datos y migraciones

- [ ] **T07 · Tablas en SQLAlchemy**
  - **Cubre:** RNF-1, RNF-3 (D8, D9, D10)
  - **Qué:** definir en `app/db/tables.py` las tablas `tickets` y `ticket_events`, con los tipos y las restricciones `CHECK` de la sección 4 del plan.
  - **Hecho cuando:** importar `app.db.tables` no da error y su `metadata` contiene las dos tablas con todas sus columnas.

- [ ] **T08 · Configuración de Alembic**
  - **Cubre:** principio 5
  - **Qué:** crear `alembic.ini` y `migrations/env.py`. `env.py` toma la URL de `DATABASE_URL`, o de una URL recibida por argumento, y usa la `metadata` de `app/db/tables.py`.
  - **Hecho cuando:** `docker compose run --rm api alembic current` se conecta y no muestra errores.

- [ ] **T09 · Migración 0001**
  - **Cubre:** RF-2.3, RNF-1, RNF-3 (D11)
  - **Qué:** escribir a mano `migrations/versions/0001_create_tickets_and_events.py`, con `revision = "0001"`. Incluye:
    - las tablas, los `CHECK` y el índice `ix_ticket_events_ticket_id_id`;
    - el trigger `ticket_events_immutable`;
    - `SET LOCAL lock_timeout = '5s'`;
    - un `downgrade` completo.
  - **Hecho cuando:** `docker compose run --rm api alembic upgrade head` termina sin error y `\d ticket_events` en psql muestra el índice y el trigger.

- [ ] **T10 · Servicio `migrate` en Compose**
  - **Cubre:** RNF-6 (D13)
  - **Qué:**
    - Agregar el servicio `migrate` (target `production`, comando `alembic upgrade head`, depende de que `db` esté `service_healthy`).
    - Hacer que `api` dependa de `migrate` con `service_completed_successfully`.
  - **Hecho cuando:** después de `docker compose down -v && docker compose up`, `migrate` termina con código 0 antes de que arranque `api`.

- [ ] **T11 · Engine y sesión**
  - **Cubre:** RF-6.4, RNF-2
  - **Qué:**
    - En `app/db/session.py`, crear el engine con `pool_pre_ping=True`, `connect_timeout=2` y `pool_timeout=2`.
    - Crear la dependencia `get_session()`, que abre la sesión y la cierra en un `finally`.
    - Hacer que `create_app` cree su propio engine.
  - **Hecho cuando:** un test crea una app con una URL válida y otra con una URL inalcanzable sin que la construcción de ninguna de las dos falle (el error de conexión recién aparece al usarla).

- [ ] **T12 · Fixtures de test**
  - **Cubre:** principio 4, RNF-7
  - **Qué:** escribir `tests/conftest.py` según la sección 10 del plan:
    - `alembic upgrade head` sobre `TEST_DATABASE_URL` al empezar la sesión;
    - `TRUNCATE … RESTART IDENTITY CASCADE` antes de cada test;
    - las fixtures `app`, `client` (con `raise_server_exceptions=False`) y `fixed_clock`;
    - el helper `make_ticket`.
  - **Hecho cuando:** `docker compose run --rm api pytest` corre sin errores de colección y la base de desarrollo no se toca.

- [ ] **T13 · Tests de migraciones**
  - **Cubre:** RF-2.3, principio 5 (D11)
  - **Qué:** escribir `tests/test_migrations.py` con dos tests:
    - la secuencia upgrade head → downgrade base → upgrade head;
    - que un `UPDATE` y un `DELETE` sobre `ticket_events` sean rechazados por el trigger.
  - **Hecho cuando:** los dos tests pasan.

---

## Bloque C — Dominio (sin FastAPI ni SQL)

- [ ] **T14 · Reloj**
  - **Cubre:** RNF-4 (D12)
  - **Qué:** crear `app/domain/clock.py` con la interfaz `Clock` y `SystemClock`. Agregar `FixedClock` en `tests/conftest.py` y la dependencia `get_clock()` en `app/api`.
  - **Hecho cuando:** un test unitario verifica que `SystemClock().now().tzinfo` es UTC, y otro que `FixedClock` devuelve la hora fijada.

- [ ] **T15 · Entidades y enums**
  - **Cubre:** RF-1.1, RF-2.1, principio 7
  - **Qué:** en `app/domain/tickets.py`, definir:
    - `Priority`, `TicketStatus` y `EventType`;
    - los dataclasses `Ticket`, `Event` y `Change`;
    - el estado inicial (`open`) y el nivel inicial (1);
    - el error `TicketNotFound`.
  - **Hecho cuando:** un test verifica que, después de importar `app.domain`, ni `fastapi` ni `sqlalchemy` están en `sys.modules`.

- [ ] **T16 · Reglas de texto**
  - **Cubre:** RF-1.2, RF-1.4
  - **Qué:** escribir las funciones que normalizan y validan `category` y `description`: `strip()`, normalización NFC, longitud en code points y rechazo de los caracteres de categoría `Cc` (la `description` admite `\n`, `\r` y `\t`). Los mensajes de error van en español (sección 7 del plan).
  - **Hecho cuando:** pasan los tests unitarios de los siguientes casos:
    - límites de 10, 5000, 9 y 5001 caracteres en `description`, y de 50 y 51 en `category`;
    - una `category` de solo espacios;
    - un NBSP en los extremos;
    - una "é" descompuesta, que tiene que contar 1;
    - un `\u0000` en `description` y un salto de línea en `category`.

- [ ] **T17 · Reglas de email**
  - **Cubre:** RF-1.2, RF-1.4
  - **Qué:** escribir la función que normaliza (quita espacios y pasa a minúsculas) y valida el email con las reglas ASCII de la sección 7 del plan.
  - **Hecho cuando:** pasan los tests unitarios de los siguientes casos:
    - `"  Ana@Cliente.COM "` da `ana@cliente.com`;
    - un email sin `@`, con dos `@` o con un dominio sin punto es rechazado;
    - un email con puntos seguidos o con un carácter no ASCII es rechazado;
    - una parte local de 65 caracteres es rechazada;
    - un email de 254 caracteres se acepta y uno de 255 se rechaza.

- [ ] **T18 · `new_ticket`**
  - **Cubre:** RF-1.1, RF-2.1
  - **Qué:** escribir `new_ticket(data, now)`, que devuelve el ticket en estado `open` y nivel 1 junto con el evento `created`, que tiene como actor el email y como cambios `status` y `level`.
  - **Hecho cuando:** un test unitario verifica todos los campos del ticket y del evento, incluido `changes == [status: null→open, level: null→1]`.

- [ ] **T19 · Casos de uso**
  - **Cubre:** RF-1.1, RF-2.2, RF-3, RF-4.4, RF-4.5, RF-5
  - **Qué:** en `app/domain/services.py`, escribir la interfaz `TicketRepository` y los casos de uso `create_ticket`, `get_ticket`, `list_tickets` y `get_ticket_events`. `create_ticket` llama a `repo.commit()` al final, y `list_tickets` aplica el corte con `max_id`.
  - **Hecho cuando:** pasan dos tests unitarios con un repositorio falso mínimo:
    - sin tickets y sin `max_id`, se obtiene una página vacía con `max_id` nulo;
    - si `get_ticket` no encuentra el ticket, lanza `TicketNotFound`.

---

## Bloque D — Persistencia

- [ ] **T20 · Repositorio: escritura y lectura puntual**
  - **Cubre:** RF-1.1, RF-2.1, RF-3.1, RF-5.1
  - **Qué:** en `app/db/repository.py`, escribir `SqlTicketRepository` con `add_ticket` (`INSERT … RETURNING id`), `add_event`, `commit`, `get_ticket` y `list_events` (ordenados por `id` ascendente).
  - **Hecho cuando:** un test de integración contra la base de test crea un ticket con su evento, hace commit y los vuelve a leer iguales, con `changes` conservando `level` como número.

- [ ] **T21 · Repositorio: listado**
  - **Cubre:** RF-4.1, RF-4.2, RF-4.4
  - **Qué:** escribir `list_tickets(filters, cutoff, limit, offset)`, que ordena por `id DESC`, `count_tickets(filters, cutoff)` y `max_ticket_id()`.
  - **Hecho cuando:** un test de integración con 5 tickets verifica el orden, que los filtros se combinan entre sí, que el corte excluye los ids mayores que `cutoff` y que `max_ticket_id()` devuelve `None` cuando la base está vacía.

---

## Bloque E — API: errores y creación

- [ ] **T22 · Problem Details y handlers**
  - **Cubre:** RF-6.1, RF-6.2, RF-6.3, RF-6.4, RF-6.5, RNF-5, RNF-8 (D7)
  - **Qué:** en `app/api/problems.py`, escribir:
    - la función que arma las respuestas `application/problem+json`;
    - los handlers de 404 y 405 de Starlette (este último conserva el header `Allow`), de `TicketNotFound`, de los errores de base que se mapean a 503, de `Exception` (500, que registra la traza en el log pero no la incluye en la respuesta) y de `RequestValidationError`;
    - la tabla de traducción de mensajes de Pydantic.

    Todos se registran en `create_app`.
  - **Hecho cuando:** pasa **CA-19**: `/tickets/` y `/inexistente` responden 404 con `type` `/problems/not-found` e `instance` igual a la ruta.

- [ ] **T23 · Schemas de salida y formato de fechas**
  - **Cubre:** RNF-4, contrato de la spec §3
  - **Qué:** en `app/api/schemas.py`, escribir `TicketOut`, `EventOut` y `TicketPage`, con un serializador de fechas que siempre usa 6 decimales y `Z`.
  - **Hecho cuando:** un test unitario serializa `datetime(2026,11,19,20,15,0, tzinfo=UTC)` como `"2026-11-19T20:15:00.000000Z"`.

- [ ] **T24 · `POST /tickets` (camino feliz)**
  - **Cubre:** RF-1.1, RF-1.2, RF-2.1
  - **Qué:**
    - Escribir `TicketCreate` con `extra="forbid"`, campos `StrictStr` con `AfterValidator` que llaman al dominio, y `priority` como `Literal`.
    - Crear el router en `app/api/tickets.py`, con una versión básica de `body.py` (`json.loads` y verificación de que el resultado es un objeto).
    - Devolver 201 con el header `Location`.
  - **Hecho cuando:** pasan **CA-1** (con `fixed_clock`) y **CA-2**.

- [ ] **T25 · Errores de validación (422)**
  - **Cubre:** RF-1.3, RF-1.4, RF-1.5 (D4)
  - **Qué:** convertir el `ValidationError` de Pydantic a 422, con una entrada por campo y los campos no permitidos listados junto con los inválidos.
  - **Hecho cuando:** pasan **CA-3**, **CA-4**, **CA-5**, **CA-6** y **CA-7**, y en ningún caso queda un ticket creado.

- [ ] **T26 · Body estricto (400 y 413)**
  - **Cubre:** RF-1.6, RF-1.7, RNF-9 (D3)
  - **Qué:** completar `app/api/body.py` según la sección 6.1 del plan: tope de 65 536 bytes por `Content-Length` y por stream, chequeo del media type, decodificación UTF-8, rechazo de claves repetidas y de `NaN`/`Infinity`, y verificación de que el resultado es un objeto.
  - **Hecho cuando:** pasan **CA-8** y **CA-9**.

- [ ] **T27 · Atomicidad de la creación**
  - **Cubre:** RF-2.2, RNF-2
  - **Qué:** escribir el test que, con `monkeypatch`, hace fallar `SqlTicketRepository.add_event`. Ajustar el código si hiciera falta.
  - **Hecho cuando:** pasa **CA-17**: la respuesta es 500 y `count(*)` da 0 tanto en `tickets` como en `ticket_events`.

---

## Bloque F — API: consulta, historial y listado

- [ ] **T28 · Validación del id de ruta y `GET /tickets/{id}`**
  - **Cubre:** RF-3.1, RF-3.2, RF-3.3 (D6)
  - **Qué:** en `app/api/query.py`, escribir la validación canónica del id (como mucho 10 dígitos antes de convertir a entero, sin ceros a la izquierda y como máximo 2 147 483 647). Crear el endpoint `GET /tickets/{id}`.
  - **Hecho cuando:** pasan **CA-10** y **CA-11**, con los ids `abc`, `0`, `-1`, `01`, `1.0` y `99999999999`.

- [ ] **T29 · `GET /tickets/{id}/events` y 405**
  - **Cubre:** RF-5.1, RF-5.2, RF-2.3, RF-6.3
  - **Qué:** crear el endpoint del historial, que reutiliza la validación del id.
  - **Hecho cuando:**
    - pasa **CA-16**;
    - pasa **CA-18**: `PUT`, `PATCH` y `DELETE` sobre `/tickets/{id}` y sobre `/tickets/{id}/events` responden 405 con `Allow`, y el historial no cambia.

- [ ] **T30 · Parseo estricto de los query params**
  - **Cubre:** RF-4.3, RF-4.6 (D5)
  - **Qué:** en `app/api/query.py`, recorrer `multi_items()` con la lista blanca de parámetros, detectando los repetidos, los vacíos, las mayúsculas, los enteros que no están en forma canónica y los valores fuera de rango. Los errores se acumulan y se devuelven juntos en un 422. Si no vienen `limit` u `offset`, se usan 20 y 0.
  - **Hecho cuando:** pasa **CA-15**, con los 10 casos que enumera.

- [ ] **T31 · `GET /tickets` (listado)**
  - **Cubre:** RF-4.1, RF-4.2, RF-4.3, RF-4.4, RF-4.5
  - **Qué:** crear el endpoint, que conecta `query.py`, `services.list_tickets` y `TicketPage`.
  - **Hecho cuando:** pasan **CA-12**, **CA-13** y **CA-14**.

---

## Bloque G — Salud, fallas y persistencia

- [ ] **T32 · `GET /health`**
  - **Cubre:** RF-7.1, RF-7.2, RF-6.4
  - **Qué:** crear `app/api/health.py`, que hace `SET LOCAL statement_timeout = '2s'` y `SELECT 1`, y devuelve 503 ante cualquier error. Sumar el healthcheck del servicio `api` en Compose.
  - **Hecho cuando:**
    - pasan **CA-20** (con una app apuntando a `127.0.0.1:1`: `POST /tickets` y `/health` responden 503) y **CA-22**;
    - `docker compose ps` muestra `api` en estado `healthy`.

- [ ] **T33 · Error inesperado sin filtrar detalles**
  - **Cubre:** RF-6.5, RNF-8
  - **Qué:** escribir el test que, con un override de dependencia, lanza un `RuntimeError`.
  - **Hecho cuando:** pasa **CA-21**: la respuesta es 500 en formato Problem Details y el cuerpo no contiene `Traceback`, `ticket` ni `SELECT`.

- [ ] **T34 · Persistencia entre instancias**
  - **Cubre:** RNF-1
  - **Qué:** escribir el test que crea un ticket con una app y lo lee con otra instancia que tiene un engine nuevo.
  - **Hecho cuando:** pasa **CA-23**.

---

## Bloque H — Cierre de la fase

- [ ] **T35 · Verificación de punta a punta**
  - **Cubre:** RNF-6, RNF-7, principio 10
  - **Qué:** correr la suite completa y probar el servicio a mano desde una máquina limpia.
  - **Hecho cuando:**
    - `docker compose down -v && docker compose up` levanta todo sin necesidad de un `.env`;
    - un `POST /tickets` hecho a mano responde 201;
    - el ticket sigue disponible después de `docker compose restart api`;
    - `docker compose run --rm api pytest` pasa sin tests salteados.

- [ ] **T36 · Trazabilidad y sincronización con la spec**
  - **Cubre:** principio 2
  - **Qué:** verificar que cada CA, del CA-1 al CA-23, tiene un test con su número en el nombre. Si algo cambió durante la implementación, actualizar `spec.md` o `plan.md`.
  - **Hecho cuando:** `grep` de `ca01` a `ca23` sobre `tests/` encuentra los 23 CA, y la spec y el plan describen lo que hace el código.

- [ ] **T37 · README mínimo**
  - **Cubre:** principio 6, RNF-6
  - **Qué:** escribir un `README.md` en español con cómo levantar el servicio, cómo correr los tests, la URL de `/docs` y enlaces a la constitución, el backlog y la spec de la fase.
  - **Hecho cuando:** una persona sin contexto puede levantar el servicio y correr los tests siguiendo solo el README.
