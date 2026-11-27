# Plan técnico — Fase 1 · MDA-1 Crear y consultar tickets

Este documento define el **cómo** para implementar [spec.md](spec.md), que define el qué y el por qué. Respeta [la constitución](../../docs/constitution.md). Cada sección indica qué requisitos (RF/RNF) cubre. Las tareas de implementación quedan para el siguiente paso.

---

## 1. Resumen de decisiones técnicas

| # | Decisión | Alternativa descartada | Por qué |
|---|---|---|---|
| D1 | **Acceso a datos síncrono**: SQLAlchemy 2.x en modo síncrono con el driver psycopg 3. FastAPI corre los endpoints síncronos en su pool de threads. | Acceso asíncrono (SQLAlchemy async con asyncpg). | El volumen esperado no lo justifica, y con la versión síncrona los tests, las fixtures y la simulación de fallas son más simples. Se puede migrar más adelante sin cambiar el contrato. |
| D2 | **SQLAlchemy Core y ORM liviano**: tablas declarativas que también usa Alembic. | SQL a mano sobre psycopg. | Alembic ya trae SQLAlchemy como dependencia, así que usarlo no suma nada nuevo, y se evita escribir el mapeo a mano. |
| D3 | **El body JSON se parsea a mano** (lectura con tope de bytes, chequeo de `Content-Type` y detección de claves repetidas) y después se valida con Pydantic. | Dejar que FastAPI parsee el body. | FastAPI no rechaza las claves repetidas (gana la última), no limita el tamaño del body y responde 422 donde la spec pide 400 (RF-1.6, RF-1.7). |
| D4 | **Validación en una sola pasada de Pydantic**: los campos son texto estricto y la prioridad es un `Literal`; `extra="forbid"` rechaza los campos no permitidos, y las reglas de negocio se aplican como validadores que llaman a funciones del dominio. | Validar en dos etapas: estructura y después reglas. | En dos etapas, si un campo sobra no se llega a validar la longitud de otro, y CA-5 exige ver los dos errores en la misma respuesta. |
| D5 | **Los query params del listado se parsean a mano**: lista blanca de nombres, sin repetidos, sin vacíos y con enteros en forma canónica. | Usar los `Query(...)` tipados de FastAPI. | FastAPI ignora los parámetros desconocidos, toma el último cuando se repiten y acepta `01` o `+1` como enteros, y la spec exige 422 para todo eso (RF-4.6). |
| D6 | **El id de la ruta se declara como texto** y se valida con la regla canónica; si no la cumple, responde 404. | Declararlo como `int`. | FastAPI respondería 422 para `abc` y aceptaría `01`, y la spec pide 404 para ambos (RF-3.3). |
| D7 | **Errores con Problem Details (RFC 9457)**, mediante exception handlers propios. | El formato `{"detail": ...}` de FastAPI. | Es lo que decidió la spec: un formato estándar, uniforme y con códigos estables (RF-6). |
| D8 | **Los ids de ticket son de tipo `integer` con `GENERATED ALWAYS AS IDENTITY`.** | `bigint` o UUID. | El rango de `integer` (hasta 2 147 483 647) es exactamente el que fija la spec. La secuencia garantiza ids únicos con creaciones simultáneas (RNF-3) y acepta huecos, como se decidió. |
| D9 | **Los enumerados se guardan como `text` con una restricción `CHECK`.** | El tipo `ENUM` nativo de PostgreSQL. | Agregarle o quitarle valores a un `ENUM` nativo en una migración es engorroso, y con `CHECK` es una línea. |
| D10 | **El historial de cambios se guarda en `changes` como `jsonb`.** | Una columna por cada campo que cambia. | Es la decisión de la spec y del principio 8: no hay que migrar el modelo en cada fase. |
| D11 | **La inmutabilidad de los eventos se garantiza también en la base**, con un trigger que rechaza `UPDATE` y `DELETE` en `ticket_events`. | Garantizarla solo en la aplicación, sin exponer endpoints. | Así el principio 8 se cumple aunque alguien escriba en la base directamente o haya un bug. El costo es una migración de pocas líneas. |
| D12 | **Reloj inyectable**: el dominio define la interfaz `Clock` y la aplicación usa `SystemClock` en UTC, que se provee como dependencia de FastAPI y se reemplaza en los tests. `created_at` lo fija la aplicación y no la base. | Que la base ponga la fecha con `DEFAULT now()`. | Es lo que pide el principio 4: CA-1 necesita fijar la hora. |
| D13 | **Migraciones en un servicio `migrate` de un solo uso dentro de Compose**, que corre antes de la API. | Correr las migraciones cuando arranca la API. | Así la migración y el servicio quedan separados, varias réplicas de la API no compiten por migrar y una migración que falla impide arrancar con un error claro. |
| D14 | **La configuración se lee del entorno** con un módulo `config.py` mínimo que usa `os.environ`. | La librería `pydantic-settings`. | Son pocas variables, y por el principio 1 no se suma una dependencia para eso. |
| D15 | **El email se valida con reglas propias en el dominio.** | La librería `email-validator`. | La spec fija reglas prácticas solo en ASCII, que se resuelven en pocas líneas. La librería implementa otro estándar (internacional, con más casos). |
| D16 | **Un solo `Dockerfile` multi-stage con cuatro etapas: `base`, `development`, `test` y `production`.** | Una imagen única con todas las dependencias, o varios Dockerfiles. | Un solo archivo define las tres imágenes, y las etapas comparten las capas de `base`, así que se construyen rápido. La imagen productiva no lleva pytest, httpx ni los tests. Desarrollo y test usan las mismas dependencias que producción, más las de test. |
| D17 | **Se mantiene la documentación OpenAPI en `/docs` y `/openapi.json`** (es la que FastAPI genera por defecto). | Desactivarla. | Sirve para verificar el contrato a mano, y no entra en conflicto con la spec: son rutas que existen. |

---

## 2. Dependencias (principio 1)

| Paquete | Uso | Justificación |
|---|---|---|
| `fastapi` | Framework HTTP. | Lo fija la constitución. Trae Pydantic v2 y Starlette. |
| `uvicorn` | Servidor ASGI. | Hace falta para servir FastAPI. Se instala sin los extras `[standard]`, porque no se necesitan. |
| `sqlalchemy` (2.x) | Acceso a datos. | Lo necesita Alembic de todas formas (D2). |
| `psycopg[binary]` (3.x) | Driver de PostgreSQL. | Es el driver mantenido actualmente. La variante binaria evita compilar dentro de la imagen. |
| `alembic` | Migraciones. | Lo fija el principio 5. |
| `pytest` (dev) | Tests. | Lo fija la constitución. |
| `httpx` (dev) | Lo necesita el `TestClient` de FastAPI. | El `TestClient` no funciona sin esta dependencia. |

Las versiones exactas se fijan en `requirements.txt` y `requirements-dev.txt` al implementar. No se agrega ninguna otra dependencia en esta fase.

---

## 3. Estructura de módulos

```
app/
  main.py              create_app(): arma la app, registra routers y handlers de error   [RF-6]
  config.py            Lee DATABASE_URL y otras variables del entorno                  [principio 9]
  domain/              Sin imports de FastAPI ni de SQLAlchemy (principio 3)
    clock.py           Interfaz Clock y SystemClock (UTC)                               [RNF-4]
    tickets.py         Enums (Priority, TicketStatus, EventType), entidades Ticket, Event y Change,
                       estado inicial, reglas de texto y email, error TicketNotFound    [RF-1.2, RF-1.4, RF-2.1]
    services.py        Interfaz TicketRepository y casos de uso: create_ticket, get_ticket,
                       list_tickets, get_ticket_events                                  [RF-1.1, RF-2, RF-3, RF-4, RF-5]
  db/
    tables.py          Tablas tickets y ticket_events (metadata que usa Alembic)        [RNF-1]
    session.py         Engine, fábrica de sesiones y dependencia get_session            [RNF-2, RF-6.4]
    repository.py      SqlTicketRepository, que implementa TicketRepository             [RF-1.1, RF-2, RF-3, RF-4, RF-5]
  api/
    tickets.py         Router de /tickets, /tickets/{id} y /tickets/{id}/events         [RF-1, RF-3, RF-4, RF-5]
    health.py          Router de /health                                                [RF-7]
    schemas.py         Modelos Pydantic de entrada y salida, y serialización de fechas  [RF-1.3–1.5, contrato]
    body.py            Lectura y parseo estricto del body JSON                          [RF-1.6, RF-1.7]
    query.py           Parseo estricto de los query params y de los ids de ruta         [RF-3.3, RF-4.6]
    problems.py        Armado de Problem Details y exception handlers                   [RF-6]
migrations/
  env.py               Toma la URL del entorno y la metadata de app/db/tables.py
  versions/0001_create_tickets_and_events.py                                            [RNF-1, D11]
alembic.ini
tests/
  conftest.py          Base de test, app, reloj fijo y limpieza entre tests
  domain/test_rules.py Tests unitarios de las reglas de texto y email, y de new_ticket
  api/test_*.py        Tests de integración por endpoint (ver la sección 10)
  test_migrations.py   Upgrade, downgrade y upgrade; trigger de inmutabilidad
docker/initdb/01-create-test-db.sql   Crea la base de test cuando arranca Postgres por primera vez
Dockerfile           Multi-stage: base → development → test → production (D16)
.dockerignore        Excluye .git, .env, __pycache__ y similares del contexto de build
docker-compose.yml, .env.example, .gitignore, requirements.txt, requirements-dev.txt
```

**Dependencias entre capas**

```
api/  ──►  domain/  ◄──  db/
api/  ──►  db/session.py    (solo para inyectar la sesión y para /health)
```

El dominio no importa nada de las otras dos capas. Los routers parsean el request, llaman a un caso de uso con un `TicketRepository` y un `Clock` inyectados, y serializan la respuesta.

**Lugar de las transiciones de estado (principio 7).** El "lugar único" es `domain/tickets.py`. En esta fase solo define el estado inicial (`open`) y el nivel inicial (1). Las fases 2 y 4 van a agregar ahí la tabla de transiciones.

---

## 4. Modelo de datos (PostgreSQL)

### Tabla `tickets` [RF-1.1, RF-3, RF-4, RNF-1, RNF-3]

| Columna | Tipo | Restricciones |
|---|---|---|
| `id` | `integer` | `GENERATED ALWAYS AS IDENTITY`, clave primaria |
| `customer_email` | `varchar(254)` | `NOT NULL` |
| `category` | `varchar(50)` | `NOT NULL`, `CHECK (char_length(category) >= 1)` |
| `priority` | `text` | `NOT NULL`, `CHECK (priority IN ('low','medium','high','critical'))` |
| `description` | `varchar(5000)` | `NOT NULL`, `CHECK (char_length(description) >= 10)` |
| `status` | `text` | `NOT NULL`, `CHECK (status IN ('open','in_progress','closed'))` |
| `level` | `smallint` | `NOT NULL`, `CHECK (level BETWEEN 1 AND 3)` |
| `created_at` | `timestamptz` | `NOT NULL` (lo fija la aplicación, D12) |

En PostgreSQL, `varchar(n)` mide caracteres (code points), igual que la spec. Los `CHECK` son una red de seguridad: la validación real ocurre antes, en la aplicación.

### Tabla `ticket_events` [RF-2, RF-5, principio 8]

| Columna | Tipo | Restricciones |
|---|---|---|
| `id` | `bigint` | `GENERATED ALWAYS AS IDENTITY`, clave primaria |
| `ticket_id` | `integer` | `NOT NULL`, `REFERENCES tickets(id) ON DELETE RESTRICT` |
| `type` | `text` | `NOT NULL`, `CHECK (type IN ('created'))`; cada fase amplía la lista |
| `actor` | `text` | `NOT NULL` |
| `occurred_at` | `timestamptz` | `NOT NULL` |
| `changes` | `jsonb` | `NOT NULL`. Es una lista de objetos `{field, from, to}` y conserva los tipos (`level` se guarda como número). |

- **Índice:** `ix_ticket_events_ticket_id_id` sobre `(ticket_id, id)`. Sirve para leer el historial en orden (RF-5.1).
- **Trigger `ticket_events_immutable`:** es de tipo `BEFORE UPDATE OR DELETE`, se ejecuta por fila y lanza una excepción (D11). Un `TRUNCATE` no lo dispara, y eso es lo que permite limpiar la base entre tests.
- **Índices secundarios en `tickets`:** no se crean en esta fase. Es un atajo: con poco volumen, la clave primaria alcanza para ordenar por `id DESC`. Hay que revisarlo en la fase 7, cuando lleguen los reportes, o si los filtros superan los 100 ms.

---

## 5. Estrategia de migraciones

1. **Única vía de cambio (principio 5).** El esquema solo cambia con migraciones de Alembic que viven en el repo. Nunca se usa `metadata.create_all()`, ni siquiera en los tests.
2. **Nombres y orden.** Los archivos se nombran `NNNN_descripcion.py` y el `revision` es el mismo número `NNNN`, sin hashes, para que el historial se lea en orden. La primera migración es `0001_create_tickets_and_events`.
3. **Migraciones escritas a mano y revisadas.** El `--autogenerate` sirve solo como borrador: los `CHECK`, el trigger y los índices siempre se escriben a mano.
4. **Independientes del código de la app.** Las migraciones no importan `app/`. Usan solo `op` y `sqlalchemy` Core, así una migración vieja no se rompe cuando cambian los modelos.
5. **Siempre con `downgrade`.** Cada migración implementa su `downgrade`, y un test verifica la secuencia upgrade → downgrade → upgrade (sección 10).
6. **Una migración aplicada no se edita.** Para corregirla se escribe otra.
7. **Migraciones de datos.** Van en archivos separados de los de esquema y tienen que ser idempotentes: se pueden correr dos veces sin efecto extra. Si afectan muchas filas, se procesan por lotes.
8. **Cambios incompatibles en fases futuras: expandir y contraer.** Primero se agrega lo nuevo, de forma compatible. Después se migran los datos. Por último, en una migración posterior, se quita lo viejo. Nunca se renombra ni se borra una columna en el mismo paso en que se empieza a usar la nueva.
9. **Bloqueos.** Cada migración fija `SET LOCAL lock_timeout = '5s'` para no quedarse esperando sobre tablas en uso.
10. **Cómo se aplican.**
    - En desarrollo, `docker compose up` corre el servicio `migrate` (`alembic upgrade head`) antes de la API (D13).
    - En los tests, la sesión de pytest corre `alembic upgrade head` sobre la base de test, así las migraciones se prueban en cada corrida.
    - Una migración que falla deja el servicio `migrate` con un código de salida distinto de 0, y en ese caso la API no arranca.

---

## 6. Contratos de los endpoints (detalle técnico)

### 6.1 Convenciones comunes
- **App.** Se crea con `FastAPI(redirect_slashes=False)`. Así `/tickets/` responde 404 en lugar de redirigir a `/tickets` [RF-6.2].
- **Formato de fechas** [RNF-4]. Todas las fechas se serializan con el formato fijo `AAAA-MM-DDTHH:MM:SS.ffffffZ`: siempre 6 decimales y `Z`, aunque los microsegundos sean 0. Se usa un serializador propio en `schemas.py`, porque Pydantic omite los decimales cuando valen 0.
- **Ids de la ruta** [RF-3.3, RF-5.2]. El id es válido si:
  - está formado solo por dígitos;
  - no empieza con 0;
  - tiene 10 dígitos como máximo;
  - su valor es como mucho 2 147 483 647.

  Si no, se lanza `TicketNotFound` y se responde 404. La longitud se verifica antes de convertir el texto a entero, para que una cadena enorme nunca llegue a la conversión.
- **Body** [RF-1.6, RF-1.7]. Lo procesa `api/body.py`, en este orden:
  1. Si el header `Content-Length` declara más de 65 536 bytes, responde 413.
  2. Lee el stream y corta apenas acumula más de 65 536 bytes; en ese caso también responde 413. Así se cubren los requests sin `Content-Length`.
  3. Si el media type del `Content-Type`, ignorando parámetros como `charset` y sin distinguir mayúsculas, no es `application/json`, responde 400.
  4. Si el body no se puede decodificar como UTF-8, responde 400.
  5. Parsea el JSON con un hook que detecta claves repetidas y otro que rechaza `NaN` e `Infinity`. Si el JSON está mal escrito, responde 400.
  6. Si el resultado no es un objeto (`dict`), responde 400.

### 6.2 `POST /tickets` [RF-1, RF-2]
1. `body.py` devuelve un `dict` (6.1).
2. Se valida con `TicketCreate.model_validate(dict)` (D4):
   - `extra="forbid"`;
   - `customer_email`, `category` y `description` son `StrictStr`, con un `AfterValidator` que normaliza y valida con las funciones del dominio;
   - `priority` es un `Literal["low","medium","high","critical"]`.

   Si la validación falla, `problems.py` convierte los errores de Pydantic en una respuesta 422 (6.7).
3. Se llama a `services.create_ticket(repo, clock, data)`, que:
   1. construye el `Ticket` y el evento `created` con `domain.tickets.new_ticket(data, now)`;
   2. guarda el ticket con `repo.add_ticket` (`INSERT … RETURNING id`);
   3. guarda el evento con `repo.add_event`;
   4. hace `repo.commit()`.

   Todo ocurre en una sola transacción: si algo falla antes del commit, la sesión se cierra con rollback [RNF-2, RF-2.2].
4. Responde 201 con `TicketOut` y el header `Location: /tickets/{id}`.

| Situación | Status |
|---|---|
| Creado | 201 |
| Body mal formado o `Content-Type` incorrecto | 400 |
| Body de más de 64 KB | 413 |
| Error de validación | 422 |
| Base no disponible | 503 |
| Error inesperado | 500 |

### 6.3 `GET /tickets/{id}` [RF-3]
Valida el id (6.1) y llama a `services.get_ticket(repo, id)`. Responde 200 con `TicketOut`, o 404 si el ticket no existe.

### 6.4 `GET /tickets` [RF-4]
1. `api/query.py` recorre todos los pares de `request.query_params.multi_items()`, que conserva los valores vacíos, y acumula los errores de todos los parámetros para devolverlos juntos:
   - los nombres permitidos son `status`, `priority`, `level`, `limit`, `offset` y `max_id`; cualquier otro es un error;
   - un parámetro repetido es un error;
   - un valor vacío es un error;
   - `status` y `priority` tienen que coincidir exactamente, con mayúsculas incluidas, con uno de sus valores;
   - los enteros tienen que estar en forma canónica (`0`, o un número sin ceros a la izquierda) y dentro de su rango: `level` de 1 a 3, `limit` de 1 a 100, `offset` de 0 a 2 147 483 647 y `max_id` de 1 a 2 147 483 647.

   Si hay algún error, responde 422.
2. Llama a `services.list_tickets(repo, filters, limit, offset, max_id)`:
   - `cutoff` es el `max_id` recibido; si no vino, es `repo.max_ticket_id()`, y si no hay tickets, la respuesta es una página vacía con `max_id: null`;
   - con `repo.list_tickets(filters, cutoff, limit, offset)` arma la página con `WHERE <filtros> AND id <= cutoff ORDER BY id DESC LIMIT … OFFSET …`;
   - con `repo.count_tickets(filters, cutoff)` obtiene `total`.

   El corte se aplica también en la primera página, para que todas las páginas usen el mismo universo de tickets [RF-4.4, RF-4.5].
3. Responde 200 con `TicketPage { items, total, limit, offset, max_id }`.

### 6.5 `GET /tickets/{id}/events` [RF-5]
Valida el id y llama a `services.get_ticket_events(repo, id)`. Si el ticket no existe, lanza `TicketNotFound`; si existe, devuelve los eventos ordenados por `id` ascendente. Responde 200 con `{ items: [EventOut] }`.

### 6.6 `GET /health` [RF-7]
1. Abre una conexión con el timeout de conexión del engine, que es de 2 s.
2. Ejecuta `SET LOCAL statement_timeout = '2s'` y después `SELECT 1`.
3. Si todo anda, responde 200 con `{"status": "ok"}`. Si hay cualquier excepción de la base o un timeout, responde 503 en formato Problem Details.

No pasa por el dominio porque no hay reglas de negocio involucradas.

### 6.7 Formato de errores: Problem Details (RFC 9457) [RF-6] *(movido desde la spec)*
Todos los errores responden con `Content-Type: application/problem+json` y este cuerpo:

```json
{
  "type": "/problems/validation-error",
  "title": "Datos inválidos",
  "status": 422,
  "detail": "La solicitud tiene 2 campos inválidos.",
  "instance": "/tickets",
  "errors": [
    { "field": "priority", "message": "Debe ser uno de: low, medium, high, critical." },
    { "field": "level", "message": "Este campo no se puede enviar." }
  ]
}
```

- **`type`** es un identificador estable y relativo. No hace falta que se pueda abrir como página.
- **`instance`** es `request.url.path`, sin el query string.
- **`errors`** solo aparece en los 422:
  - tiene una entrada por campo o parámetro;
  - si Pydantic devuelve más de un error para el mismo campo, se queda el primero, en este orden: tipo, obligatoriedad, formato o longitud;
  - los campos no permitidos (`extra_forbidden`) se listan junto con los demás.
- Los tests verifican el conjunto de `field`, no el texto de los mensajes.

| Status | `type` | `title` | Lo origina |
|---|---|---|---|
| 400 | `/problems/malformed-request` | Solicitud mal formada | `MalformedRequest` (`body.py`) |
| 404 | `/problems/not-found` | Recurso no encontrado | `TicketNotFound`, o un 404 de Starlette (ruta inexistente) |
| 405 | `/problems/method-not-allowed` | Método no permitido | Un 405 de Starlette. Se conservan sus headers, incluido `Allow`. |
| 413 | `/problems/payload-too-large` | Solicitud demasiado grande | `PayloadTooLarge` (`body.py`) |
| 422 | `/problems/validation-error` | Datos inválidos | El `ValidationError` de Pydantic, `InvalidQuery` (`query.py`) o, por defecto, el `RequestValidationError` de FastAPI |
| 500 | `/problems/internal-error` | Error interno | Cualquier `Exception` no prevista. Se registra en el log con la traza, pero la respuesta no la incluye [RNF-8]. |
| 503 | `/problems/service-unavailable` | Servicio no disponible | `OperationalError`, `InterfaceError` o `TimeoutError` (del pool) de SQLAlchemy [RF-6.4] |

**Mensajes en español** [principio 6]. `problems.py` traduce los `type` de error de Pydantic:

| Error de Pydantic | Mensaje |
|---|---|
| `missing` | "Este campo es obligatorio." |
| `string_type` | "Debe ser un texto." |
| `literal_error` | "Debe ser uno de: …" |
| `extra_forbidden` | "Este campo no se puede enviar." |
| `value_error` | El mensaje que lanzó el dominio |
| cualquier otro | "Valor inválido." |

Los mensajes de las reglas del dominio ya están escritos en español.

---

## 7. Reglas del dominio (`domain/tickets.py`) [RF-1.2, RF-1.4]
*(Detalle técnico movido desde la spec)*

- **Texto (`category` y `description`).**
  1. Se quitan los espacios de los extremos con `str.strip()`. Sin argumentos, quita todo lo que Unicode considera espacio, incluido el NBSP.
  2. Se normaliza a la forma NFC.
  3. La longitud se mide con `len()`, es decir, en code points.
  4. Se rechazan los caracteres de categoría Unicode `Cc` (caracteres de control). La `description` admite `\n`, `\r` y `\t`; la `category` no admite ninguno.
- **Email.**
  1. Se quitan los espacios de los extremos y se pasa a minúsculas.
  2. Tiene que ser ASCII, con caracteres de 0x21 a 0x7E (imprimibles y sin espacios).
  3. Tiene que tener exactamente un `@`.
  4. La parte local tiene de 1 a 64 caracteres.
  5. El dominio tiene al menos dos etiquetas. Cada etiqueta no está vacía y usa solo letras, dígitos y `-`.
  6. El largo total es de 254 caracteres como máximo.
- **Errores.** Cada regla lanza un `ValueError` con un mensaje en español. Pydantic lo recoge como `value_error` (D4).
- **`new_ticket(data, now)`.** Devuelve el ticket con estado `open`, nivel 1 y `created_at = now`, junto con el evento `created`:
  - `actor` es el `customer_email`;
  - `occurred_at` es `now`;
  - `changes` es `[status: null→open, level: null→1]`.

---

## 8. Reloj, configuración y transacciones

- **Reloj** [RNF-4, principio 4]. Hay una dependencia `get_clock()` que devuelve `SystemClock`, cuyo `now()` es `datetime.now(timezone.utc)`. En los tests se reemplaza con `app.dependency_overrides[get_clock] = lambda: FixedClock(...)`.
- **Configuración** [principio 9]. Hay dos variables de entorno: `DATABASE_URL` (obligatoria) y `TEST_DATABASE_URL` (solo para los tests).
  - En el repo solo está `.env.example`, con valores de desarrollo local, y `.gitignore` excluye `.env`.
  - Compose carga `.env.example` y después, si existe, `.env`, que pisa los valores (`env_file` con `required: false`). Así el servicio arranca con un solo comando en una máquina limpia (RNF-6) sin credenciales reales en el repo.
- **Engine** [RF-6.4, RF-7].
  - `pool_pre_ping=True`, para descartar conexiones muertas.
  - `connect_timeout=2` en los argumentos de conexión.
  - `pool_timeout=2`.

  Cuando la base no está disponible, falla rápido y se mapea a 503.
- **Sesión por request** [RNF-2]. Hay una dependencia `get_session()` que abre una `Session`, la entrega y la cierra en un `finally`. Si quedó una transacción sin commit, se descarta, y así una falla nunca deja datos a medias. El commit es explícito y lo hace el caso de uso (`repo.commit()`) antes de responder, así la respuesta nunca sale antes de que los datos se hayan guardado.
- **Aplicación como fábrica.** `create_app(database_url)` construye la app con su propio engine. `app.main:app = create_app(config.DATABASE_URL)` es lo que levanta uvicorn. Los tests crean instancias apuntando a la base de test, o a una URL inalcanzable para simular la base caída (CA-20 y CA-23).

---

## 9. Docker Compose y arranque [RNF-1, RNF-6, principios 1, 4 y 10]

| Servicio | Imagen | Qué hace | Depende de |
|---|---|---|---|
### Etapas del `Dockerfile` (D16)

| Etapa | Parte de | Qué agrega | Para qué se usa |
|---|---|---|---|
| `base` | `python:3.12-slim` | Un usuario sin privilegios de root, `WORKDIR /app`, `PYTHONDONTWRITEBYTECODE`, `PYTHONUNBUFFERED` y la instalación de `requirements.txt`. La instalación va antes de copiar el código, para aprovechar la caché de capas. | Es la base común; no se usa sola. |
| `development` | `base` | Instala `requirements-dev.txt`. El código no se copia: se monta desde el host. El comando es `uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload`. | Desarrollo local con Compose. Los cambios en el código se reflejan sin reconstruir la imagen. |
| `test` | `development` | Copia `app/`, `migrations/`, `alembic.ini` y `tests/`. El comando es `pytest`. | CI, o correr los tests sobre una imagen autocontenida, sin montar el código. |
| `production` | `base` | Copia solo `app/`, `migrations/` y `alembic.ini`. El comando es `uvicorn app.main:app --host 0.0.0.0 --port 8000`, sin `--reload`. | Despliegue. No incluye ni pytest ni httpx ni los tests. |

- `production` es la última etapa del archivo. Así, un `docker build .` sin `--target` produce la imagen productiva por defecto, y no hay forma de desplegar la de desarrollo por descuido.
- `--reload` usa el detector de cambios que trae uvicorn de serie (`StatReload`). No hace falta sumar `watchfiles`, así que no se agrega ninguna dependencia.

### Servicios de `docker-compose.yml`

| Servicio | Imagen | Qué hace | Depende de |
|---|---|---|---|
| `db` | `postgres:16` | Usa un volumen con nombre, `pgdata`, para que los datos persistan [RNF-1]. Tiene un healthcheck con `pg_isready`, y en el primer arranque monta `docker/initdb/` para crear la base de test. | — |
| `migrate` | `build.target: production` | Corre `alembic upgrade head` y termina. Al usar la imagen productiva, se verifica en cada arranque que esa imagen puede migrar por sí sola. | `db` (`service_healthy`) |
| `api` | `build.target: development` | Monta `./:/app`, corre uvicorn con `--reload` y publica el puerto 8000. Tiene un healthcheck que llama a `/health` con un script corto en Python, porque la imagen slim no trae curl. | `migrate` (`service_completed_successfully`) |

### Comandos
- `docker compose up` levanta el servicio completo en modo desarrollo.
- `docker compose run --rm api pytest` corre los tests (principio 4). Funciona porque `api` usa la etapa `development`, que trae las dependencias de test.
- `docker build --target test -t mesa-ayuda:test . && docker run --rm --network <red de compose> -e TEST_DATABASE_URL=… mesa-ayuda:test` corre los tests en CI con la imagen autocontenida.
- `docker build -t mesa-ayuda .` construye la imagen productiva.

---

## 10. Estrategia de tests [principio 4, RNF-7]

**Niveles**
1. **Unitarios del dominio** (`tests/domain/`). No usan base ni HTTP. Cubren las reglas de texto y email (límites, Unicode y caracteres de control) y `new_ticket`. Son rápidos y determinísticos.
2. **De integración de la API** (`tests/api/`). Usan el `TestClient` de FastAPI contra un PostgreSQL real: la base de test, separada de la de desarrollo. Cubren los criterios de aceptación de punta a punta, incluido el formato de los errores.
3. **De migraciones** (`tests/test_migrations.py`). Verifican la secuencia upgrade head → downgrade base → upgrade head, y que un `UPDATE` o un `DELETE` sobre `ticket_events` falle por el trigger (D11).

**Fixtures (`conftest.py`)**
- Al empezar la sesión: `alembic upgrade head` sobre `TEST_DATABASE_URL`.
- En cada test:
  - `TRUNCATE tickets, ticket_events RESTART IDENTITY CASCADE`, así cada test arranca con la base vacía;
  - una app creada con `create_app(TEST_DATABASE_URL)`;
  - un `client` (`TestClient(app, raise_server_exceptions=False)`, para poder ver los 500);
  - un `fixed_clock` que reemplaza a `get_clock`.
- Helper `make_ticket(**overrides)` con un payload válido por defecto.
- Los tests nunca suponen ids concretos: usan los que devuelve la respuesta, por la decisión de aceptar huecos.

**Simulación de fallas**
| CA | Cómo se simula |
|---|---|
| CA-17 | `monkeypatch` reemplaza `SqlTicketRepository.add_event` para que lance un error. Se verifica que la respuesta sea 500 y que `SELECT count(*)` dé 0 en las dos tablas. |
| CA-20 | Una app creada con una URL inalcanzable (`127.0.0.1`, puerto 1). Se verifica que `POST /tickets` y `GET /health` respondan 503. |
| CA-21 | Un override de dependencia que lanza `RuntimeError`. Se verifica que la respuesta sea 500 y que el cuerpo no contenga `Traceback` ni nombres de tablas. |
| CA-23 | Se crea un ticket con una instancia de la app; después se crea otra instancia, con un engine nuevo, y se verifica que lee el ticket y su historial iguales. |

**Trazabilidad entre criterios de aceptación y tests**
| Archivo | CA |
|---|---|
| `tests/api/test_create_ticket.py` | CA-1 a CA-9 |
| `tests/api/test_get_ticket.py` | CA-10, CA-11 |
| `tests/api/test_list_tickets.py` | CA-12 a CA-15 |
| `tests/api/test_events.py` | CA-16, CA-17, CA-18 |
| `tests/api/test_errors.py` | CA-19, CA-21 |
| `tests/api/test_health.py` | CA-20, CA-22 |
| `tests/api/test_persistence.py` | CA-23 |
| `tests/domain/test_rules.py` | Refuerza CA-6 y CA-7 a nivel unitario |

Cada test lleva en su nombre o en su docstring el CA que cubre (por ejemplo `test_ca05_extra_and_invalid_fields_listed_together`), así se puede rastrear desde la spec.

**Criterio para cerrar la fase.**
- `docker compose run --rm api pytest` tiene que pasar sin tests salteados (principio 10).
- Hay que verificar a mano que la imagen productiva no trae dependencias de test: `docker run --rm mesa-ayuda python -c "import pytest"` tiene que fallar.

---

## 11. Trazabilidad de los requisitos

| RF / RNF | Dónde se implementa | Dónde se prueba |
|---|---|---|
| RF-1.1 | `api/tickets.py`, `services.create_ticket`, `repository.add_ticket` | CA-1 |
| RF-1.2 | `domain/tickets.py` (reglas) y `api/schemas.py` (AfterValidator) | CA-2, unitarios |
| RF-1.3 – RF-1.5 | `api/schemas.py` (`extra="forbid"`, tipos estrictos) y `api/problems.py` | CA-3, CA-4, CA-5, CA-6, CA-7 |
| RF-1.6, RF-1.7 | `api/body.py` | CA-8, CA-9 |
| RF-2.1 | `domain.tickets.new_ticket`, `repository.add_event` | CA-1 |
| RF-2.2 | Transacción única y commit explícito (sección 8) | CA-17 |
| RF-2.3 | No hay rutas de escritura sobre eventos, más el trigger (D11) | CA-18, test de migraciones |
| RF-3.1 – RF-3.3 | `api/query.py` (id), `services.get_ticket` | CA-10, CA-11 |
| RF-4.1 – RF-4.6 | `api/query.py`, `services.list_tickets`, `repository.list_tickets` y `count_tickets` | CA-12 a CA-15 |
| RF-5.1, RF-5.2 | `services.get_ticket_events`, `repository.list_events` | CA-1, CA-16 |
| RF-6.1 – RF-6.5 | `api/problems.py`, `redirect_slashes=False` y la configuración del engine | CA-8, CA-11, CA-18 a CA-21 |
| RF-7.1, RF-7.2 | `api/health.py` | CA-20, CA-22 |
| RNF-1 | Volumen `pgdata` y migraciones | CA-23 |
| RNF-2 | Sesión por request con commit explícito | CA-17 |
| RNF-3 | `IDENTITY` (D8) | Garantizado por la base; no se testea aparte |
| RNF-4 | `Clock` y el serializador de fechas | CA-1 |
| RNF-5 | Mensajes de `problems.py` y del dominio | CA-8, CA-11 |
| RNF-6 | Compose con `migrate`, `env_file` opcional | Verificación manual de `docker compose up` en una máquina limpia, al cerrar la fase |
| RNF-7 | Sección 10 | — |
| RNF-8 | El handler de 500 no expone detalles y el log va solo al servidor | CA-21 |
| RNF-9 | `api/body.py` | CA-9 |

---

## 12. Riesgos y atajos conocidos

- **Huecos en los ids, y tickets que aparecen dentro del corte después de la primera página.** Una transacción concurrente que obtuvo un id menor que `max_id` puede confirmarse después de la primera consulta. En ese caso, el ticket aparece en las páginas siguientes y puede provocar un repetido. Es un caso raro y aceptado.
- **Sin índices secundarios.** Revisar en la fase 7, o si un listado filtrado supera los 100 ms.
- **Sin autenticación (riesgo aceptado en la spec).** Cualquiera con acceso a la red puede leer los emails, y el actor de los eventos no se verifica.
- **Datos de `.env.example`.** Son credenciales solo para desarrollo local. No se usan en ningún otro entorno.

---

## 13. Cambios aplicados a la spec junto con este plan
Para que la spec quede en el qué y el por qué, pasaron a este plan:
- El formato Problem Details completo (6.7). La spec ahora habla de un "formato uniforme de errores".
- El detalle de la normalización Unicode (NFC, code points y categoría `Cc`) (sección 7).
- El formato exacto de las fechas (6.1). La spec mantiene "UTC con precisión de microsegundos".
- La mecánica de lectura y parseo del body (6.1). La spec mantiene el comportamiento observable: qué se rechaza y con qué status.
- Se agregó a la spec la documentación interactiva en `/docs` (D17), para que la spec y el código coincidan.
