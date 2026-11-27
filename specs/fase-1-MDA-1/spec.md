# Spec — Fase 1 · MDA-1 Crear y consultar tickets

## 1. Contexto
Mesa de Ayuda es una API para gestionar tickets de soporte con SLA y escalamiento. Esta fase arma la base: los clientes registran tickets y estos se pueden consultar. Todo lo que viene después (asignar, escalar, cerrar, SLA y reportes) trabaja sobre estos tickets y su historial de eventos. Por eso en esta fase también se fijan el formato de errores, la auditoría y el chequeo de salud del servicio.

- **Producto (Martín):** un ticket tiene cliente, categoría, prioridad y descripción.
- **Operaciones (Sofía):** va a necesitar filtrar los tickets por estado, prioridad y nivel.
- **Ingeniería (Lucía):** el servicio tiene que ser confiable; los datos no se pierden y los errores son claros y predecibles.

## 2. Modelo de datos conceptual

### Ticket
| Campo | Tipo | Lo fija | Reglas |
|---|---|---|---|
| `id` | entero | sistema | Entero positivo entre 1 y 2 147 483 647, único y asignado en orden creciente. Nunca se reutiliza. Puede tener huecos (por ejemplo, si una creación falla). |
| `customer_email` | texto | cliente | Obligatorio. Tiene que cumplir las reglas de email (ver más abajo). Se guarda sin espacios en los extremos y en minúsculas. |
| `category` | texto | cliente | Obligatorio. Texto libre de 1 a 50 caracteres, de una sola línea y sin caracteres de control. |
| `priority` | enumerado | cliente | Obligatorio. Uno de `low`, `medium`, `high` o `critical`, en minúsculas exactas. |
| `description` | texto | cliente | Obligatorio. De 10 a 5000 caracteres. Admite saltos de línea, retorno de carro y tabs, pero ningún otro carácter de control. |
| `status` | enumerado | sistema | Vale `open` al crear el ticket. Los valores del ciclo de vida son `open`, `in_progress` y `closed`; las transiciones entre ellos se definen en la spec de cada fase que las introduce. |
| `level` | entero | sistema | Vale 1 al crear el ticket. Los valores posibles son 1, 2 y 3. |
| `created_at` | fecha y hora UTC | sistema | Momento de la creación, tomado del reloj del sistema. |

**Reglas de texto (`category` y `description`).** Antes de validar, se quitan de los extremos todos los espacios en blanco: espacio, tab, salto de línea, espacio no separable, etc. Además, el texto se lleva a una forma Unicode canónica, para que el mismo texto escrito de dos maneras distintas mida lo mismo. Así, una "é" cuenta siempre 1 carácter, y un emoji compuesto puede contar más de 1.

**Reglas de email (`customer_email`).** Antes de validar, se quitan los espacios de los extremos y se pasa todo a minúsculas. Después tiene que cumplir:
- Solo caracteres ASCII imprimibles, sin espacios.
- Exactamente un `@`.
- Antes del `@` (parte local), de 1 a 64 caracteres.
- Después del `@` (dominio), al menos dos etiquetas separadas por puntos. Cada etiqueta usa solo letras, dígitos y guiones y no puede quedar vacía; por eso no hay puntos seguidos ni puntos en los extremos.
- Largo total de 254 caracteres como máximo.

### Evento
Registra un cambio de un ticket. Es inmutable: nunca se modifica ni se borra.

| Campo | Tipo | Reglas |
|---|---|---|
| `id` | entero | Único y creciente; define el orden del historial. |
| `ticket_id` | entero | Ticket al que pertenece. |
| `type` | enumerado | En esta fase solo existe `created`. |
| `actor` | texto | Quién hizo el cambio. Es un valor **declarado y no verificado**, porque no hay autenticación. En `created` es el `customer_email` del ticket. |
| `occurred_at` | fecha y hora UTC | En `created` coincide con el `created_at` del ticket. |
| `changes` | lista | Un elemento `{ "field", "from", "to" }` por cada campo que cambió. En `created` hay dos: `status` de `null` a `open` y `level` de `null` a `1`. |

## 3. Contrato de la API

### Convenciones generales
- **Fechas:** en UTC, con precisión de microsegundos (por ejemplo `2026-11-19T20:15:00.123456Z`).
- **Documentación:** la API publica su documentación interactiva en `/docs`.
- **Idioma:** los nombres de los campos y los valores de los enumerados van en inglés; los mensajes van en español.
- **Rutas:** se comparan de forma exacta. `/tickets/` no es lo mismo que `/tickets` y responde 404.
- **Ids en la ruta:** un id válido se escribe en decimal, sin signo, sin ceros a la izquierda, sin decimales y entre 1 y 2 147 483 647. Cualquier otro valor se trata como un ticket inexistente y responde 404.
- **Body de los requests:** tiene que ser un objeto JSON, con `Content-Type: application/json`, y no puede superar los 64 KB (65 536 bytes).

### `POST /tickets` — crear un ticket
Request:
```json
{ "customer_email": "ana@cliente.com", "category": "Facturación", "priority": "high", "description": "Me cobraron dos veces el mes de octubre." }
```
- `201 Created`: devuelve el ticket completo y el header `Location: /tickets/{id}` (URI relativa).
- `400`: el body no es un objeto JSON válido. Esto incluye un body vacío, un JSON mal escrito, un JSON que no es un objeto (`[]`, `null`, `"texto"`), claves repetidas o un `Content-Type` distinto de `application/json`.
- `413`: el body supera los 64 KB.
- `422`: falta un campo obligatorio, un valor tiene un tipo o un formato inválido, o el request trae un campo no permitido.

Ticket (respuesta):
```json
{ "id": 42, "customer_email": "ana@cliente.com", "category": "Facturación", "priority": "high", "description": "Me cobraron dos veces el mes de octubre.", "status": "open", "level": 1, "created_at": "2026-11-19T20:15:00.123456Z" }
```

### `GET /tickets/{id}` — consultar un ticket
- `200`: devuelve el ticket.
- `404`: el ticket no existe o el id no es válido.

### `GET /tickets` — listar tickets
Parámetros opcionales:

| Parámetro | Valores válidos | Por defecto |
|---|---|---|
| `status` | `open`, `in_progress`, `closed` | sin filtro |
| `priority` | `low`, `medium`, `high`, `critical` | sin filtro |
| `level` | `1`, `2`, `3` | sin filtro |
| `limit` | entero de 1 a 100 | 20 |
| `offset` | entero de 0 a 2 147 483 647 | 0 |
| `max_id` | entero de 1 a 2 147 483 647 | sin corte |

Reglas de los parámetros:
- Si se combinan varios filtros, el ticket tiene que cumplirlos todos.
- Los valores distinguen mayúsculas. Los números se escriben en decimal, sin signo, sin ceros a la izquierda y sin decimales ni exponente.
- Un parámetro desconocido, repetido o vacío responde 422.
- **Corte con `max_id`:** solo se consideran los tickets con `id ≤ max_id`, también para calcular `total`. Sirve para recorrer las páginas siguientes sin que se cuelen los tickets creados después de la primera consulta.

Respuesta `200`:
```json
{ "items": [ { "...": "Ticket" } ], "total": 57, "limit": 20, "offset": 0, "max_id": 57 }
```
- Los tickets van ordenados por `id` descendente, es decir, del más nuevo al más viejo.
- `total` es la cantidad de tickets que cumplen los filtros y el corte.
- `max_id` devuelve el valor enviado en el request. Si no se envió, devuelve el id más alto que existe en ese momento, o `null` si no hay ningún ticket.
- `422`: un parámetro es desconocido, está repetido, vacío o tiene un valor inválido.

### `GET /tickets/{id}/events` — historial de un ticket
Respuesta `200`, con los eventos en el orden en que se registraron (por `id` de evento ascendente):
```json
{ "items": [ { "id": 1, "ticket_id": 42, "type": "created", "actor": "ana@cliente.com", "occurred_at": "2026-11-19T20:15:00.123456Z",
               "changes": [ { "field": "status", "from": null, "to": "open" }, { "field": "level", "from": null, "to": 1 } ] } ] }
```
- `404`: el ticket no existe o el id no es válido.

### `GET /health` — estado del servicio
- `200`: `{ "status": "ok" }`. El servicio leyó su almacenamiento de datos en menos de 2 segundos.
- `503`: el almacenamiento no respondió en 2 segundos o devolvió un error.

### Errores
Todos los errores tienen el mismo formato uniforme, basado en un estándar. Incluyen:
- un identificador estable del tipo de error, para que el cliente lo distinga desde su código;
- un título y un detalle en español;
- la ruta que originó el error.

Los errores de validación incluyen además una entrada por cada campo o parámetro con problemas; los campos no permitidos aparecen junto con los inválidos. Ningún error expone detalles internos. El formato exacto está definido en el plan técnico.

| Status | Situación |
|---|---|
| 400 | Solicitud mal formada: el body no es un objeto JSON válido |
| 404 | Recurso no encontrado: el ticket no existe, el id no es válido o la ruta no existe |
| 405 | Método no permitido en una ruta que existe (indica los métodos permitidos) |
| 413 | Solicitud demasiado grande |
| 422 | Datos inválidos |
| 500 | Error interno inesperado |
| 503 | Servicio no disponible: el almacenamiento de datos no responde |

## 4. Requisitos funcionales (EARS)

**RF-1 Crear un ticket**
- RF-1.1 Cuando reciba una solicitud de creación válida, el sistema deberá registrar el ticket con estado `open`, nivel 1, un id nuevo y `created_at` tomado del reloj del sistema, y deberá responder 201 con el ticket y el header `Location`.
- RF-1.2 El sistema deberá aplicar las reglas de texto y de email de la sección 2 antes de validar los campos.
- RF-1.3 Si falta un campo obligatorio, entonces el sistema deberá responder 422, nombrar cada campo faltante y no crear nada.
- RF-1.4 Si un campo tiene un tipo incorrecto o un valor que no cumple sus reglas, entonces el sistema deberá responder 422, nombrar cada campo inválido y no crear nada.
- RF-1.5 Si la solicitud trae un campo no permitido (por ejemplo `id`, `status`, `level`, `created_at` o uno desconocido), entonces el sistema deberá responder 422, nombrar ese campo y no crear nada.
- RF-1.6 Si el body no es un objeto JSON válido, o si el `Content-Type` no es `application/json`, entonces el sistema deberá responder 400.
- RF-1.7 Si el body supera los 64 KB, entonces el sistema deberá responder 413 sin procesarlo.

**RF-2 Registrar el evento de creación**
- RF-2.1 Cuando cree un ticket, el sistema deberá registrar en la misma operación un evento `created`, con el `customer_email` como actor, `occurred_at` igual a `created_at` y los cambios `status` (`null` → `open`) y `level` (`null` → `1`).
- RF-2.2 Si no puede registrar el evento, entonces el sistema no deberá guardar el ticket.
- RF-2.3 El sistema no deberá ofrecer ninguna operación para modificar ni borrar eventos.

**RF-3 Consultar un ticket**
- RF-3.1 Cuando se pida un ticket que existe, el sistema deberá devolverlo con 200.
- RF-3.2 Si el ticket pedido no existe, entonces el sistema deberá responder 404.
- RF-3.3 Si el id de la ruta no es un id válido, entonces el sistema deberá responder 404.

**RF-4 Listar tickets**
- RF-4.1 Cuando se pida el listado, el sistema deberá devolver los tickets ordenados por `id` descendente, junto con `total`, `limit`, `offset` y `max_id`.
- RF-4.2 Cuando el listado incluya filtros, el sistema deberá devolver solo los tickets que cumplan todos.
- RF-4.3 Cuando el listado no incluya `limit` u `offset`, el sistema deberá usar 20 y 0, respectivamente.
- RF-4.4 Cuando el listado incluya `max_id`, el sistema deberá considerar solo los tickets con `id ≤ max_id`, tanto en `items` como en `total`.
- RF-4.5 Cuando el listado no incluya `max_id`, el sistema deberá devolver en `max_id` el id más alto que exista en ese momento, o `null` si no hay ningún ticket.
- RF-4.6 Si un parámetro es desconocido, está repetido, vacío o tiene un valor inválido, entonces el sistema deberá responder 422 y nombrar ese parámetro.

**RF-5 Consultar el historial**
- RF-5.1 Cuando se pida el historial de un ticket que existe, el sistema deberá devolver sus eventos ordenados por `id` de evento ascendente.
- RF-5.2 Si el ticket no existe o el id no es válido, entonces el sistema deberá responder 404.

**RF-6 Errores**
- RF-6.1 El sistema deberá responder todos los errores con el formato uniforme de errores, con el título y el detalle en español y la ruta que originó el error.
- RF-6.2 Si la ruta pedida no existe, entonces el sistema deberá responder 404.
- RF-6.3 Si el método no está soportado en una ruta que existe, entonces el sistema deberá responder 405 con el header `Allow`.
- RF-6.4 Si el almacenamiento de datos no está disponible, entonces el sistema deberá responder 503 en cualquier endpoint.
- RF-6.5 Si ocurre un error inesperado, entonces el sistema deberá responder 500 sin exponer detalles internos.

**RF-7 Estado del servicio**
- RF-7.1 Mientras el almacenamiento de datos responda a una lectura mínima en menos de 2 segundos, el sistema deberá responder 200 en el chequeo de salud.
- RF-7.2 Si el almacenamiento de datos no responde en 2 segundos o devuelve un error, entonces el sistema deberá responder 503 en el chequeo de salud.

## 5. Criterios de aceptación (Dado / Cuando / Entonces)
- **CA-1 (RF-1.1, RF-2.1, RF-5.1):** Dado el reloj del sistema fijado en `2026-11-19T20:15:00.000000Z`, cuando se crea un ticket válido, entonces:
  - la respuesta es 201 con un `id` entero positivo, `status` `open`, `level` 1 y `created_at` igual a la hora fijada;
  - el header `Location` es `/tickets/{id}`;
  - el historial tiene un único evento `created`, con el email del cliente como actor, la misma hora y los cambios de `status` y `level`.
- **CA-2 (RF-1.2):** Dado un request con `customer_email` igual a `"  Ana@Cliente.COM "` y `category` igual a `" Facturación\t"`, cuando se crea el ticket, entonces se guardan `ana@cliente.com` y `Facturación`.
- **CA-3 (RF-1.3):** Dado un request `{}`, cuando se envía, entonces la respuesta es 422, `errors` lista exactamente los 4 campos obligatorios y no se crea ningún ticket.
- **CA-4 (RF-1.4):** Dado un request con `priority` igual a `"urgent"`, `"High"` o `1`, cuando se envía, entonces la respuesta es 422 con un error en `priority`.
- **CA-5 (RF-1.4, RF-1.5):** Dado un request que trae `"level": 3` y una `description` de 9 caracteres, cuando se envía, entonces la respuesta es 422, `errors` tiene una entrada para `level` y otra para `description`, y no se crea ningún ticket.
- **CA-6 (RF-1.4, longitudes):** Cuando se envían los siguientes valores, entonces se obtiene el resultado indicado:
  - `description` de 10 y de 5000 caracteres, `category` de 50 caracteres y email de 254 caracteres: se aceptan.
  - `description` de 9 y de 5001 caracteres, `category` de 51 caracteres o de solo espacios, y email de 255 caracteres: dan 422.
- **CA-7 (RF-1.4, contenido):** Cuando la `description` trae un `\u0000`, la `category` trae un salto de línea o el email no tiene `@`, tiene dos `@` o tiene un dominio sin punto, entonces la respuesta es 422 en el campo correspondiente.
- **CA-8 (RF-1.6):** Cuando el body es un JSON mal escrito, `[]`, `null`, un body vacío, un JSON con claves repetidas o un request con `Content-Type: text/plain`, entonces la respuesta es 400 con el formato uniforme de errores.
- **CA-9 (RF-1.7):** Cuando el body supera los 64 KB, entonces la respuesta es 413.
- **CA-10 (RF-3.1):** Dado un ticket creado, cuando se consulta `GET /tickets/{id}`, entonces la respuesta es 200 con los mismos datos que devolvió la creación.
- **CA-11 (RF-3.2, RF-3.3):** Cuando se consulta un id que no existe, o los ids `abc`, `0`, `-1`, `01`, `1.0` o `99999999999`, entonces la respuesta es 404 con el formato uniforme de errores, en español.
- **CA-12 (RF-4.1, RF-4.2):** Dados 3 tickets `high` y 2 `low`, creados de forma intercalada, cuando se lista con `priority=high&level=1`, entonces se obtienen los 3 tickets `high` en orden de `id` descendente y `total` es 3.
- **CA-13 (RF-4.3):** Dados 25 tickets, cuando se lista sin parámetros, entonces se obtienen 20 tickets con `total` 25, `limit` 20 y `offset` 0. Con `offset=20` se obtienen los 5 restantes.
- **CA-14 (RF-4.4, RF-4.5):** Dados 3 tickets, cuando se lista con `limit=2`, entonces la respuesta trae en `max_id` el id del tercer ticket. Después se crea un cuarto ticket. Al listar con `limit=2&offset=2&max_id={ese valor}`, se obtiene solo el ticket más viejo, `total` es 3 y el ticket nuevo no aparece.
- **CA-15 (RF-4.6):** Cuando se lista con alguno de `level=5`, `level=01`, `priority=urgent`, `priority=HIGH`, `priority=`, `limit=101`, `limit=1e2`, `max_id=0`, `foo=1` o `priority=high&priority=low`, entonces la respuesta es 422 y `errors` nombra el parámetro.
- **CA-16 (RF-5.2):** Cuando se pide el historial de un ticket que no existe o de `/tickets/abc/events`, entonces la respuesta es 404.
- **CA-17 (RF-2.2):** Dado que la prueba provoca una falla al registrar el evento, cuando se crea un ticket, entonces la respuesta es 500 y no queda guardado ni el ticket ni el evento.
- **CA-18 (RF-2.3, RF-6.3):** Cuando se envía `PUT`, `PATCH` o `DELETE` a `/tickets/{id}/events` o a `/tickets/{id}`, entonces la respuesta es 405 con el header `Allow`, y el historial no cambia.
- **CA-19 (RF-6.2):** Cuando se pide `/tickets/` (con barra final) o `/inexistente`, entonces la respuesta es 404 con el formato uniforme de errores.
- **CA-20 (RF-6.4, RF-7.2):** Dado que la prueba simula que el almacenamiento de datos no está disponible, cuando se llama a `POST /tickets` y a `GET /health`, entonces ambos responden 503.
- **CA-21 (RF-6.5):** Dado que la prueba provoca un error inesperado, cuando se procesa el request, entonces la respuesta es 500 con el formato uniforme de errores y sin trazas, consultas ni nombres internos.
- **CA-22 (RF-7.1):** Con el servicio funcionando, `GET /health` responde 200 con `{ "status": "ok" }`.
- **CA-23 (RNF-1):** Dado un ticket creado por una instancia del servicio, cuando una instancia nueva lo consulta, entonces obtiene el ticket y su historial sin cambios.

## 6. Requisitos no funcionales
- **RNF-1 Persistencia:** los tickets y los eventos no se pierden al reiniciar el servicio.
- **RNF-2 Atomicidad:** el ticket y su evento de creación se guardan juntos o no se guarda ninguno.
- **RNF-3 Concurrencia:** dos creaciones simultáneas nunca reciben el mismo id.
- **RNF-4 Tiempo:** todas las fechas salen de un reloj en UTC, sin importar la zona horaria del servidor. Las pruebas pueden fijar la hora de ese reloj.
- **RNF-5 Idioma:** los mensajes y los errores van en español; los campos y los valores de los enumerados, en inglés.
- **RNF-6 Arranque:** el servicio completo se levanta con un solo comando en una máquina limpia.
- **RNF-7 Pruebas:** cada criterio de aceptación tiene al menos una prueba automatizada; ninguno se verifica a mano.
- **RNF-8 Seguridad:**
  - Los errores nunca exponen detalles internos (trazas, consultas ni nombres de tablas).
  - La API no tiene autenticación. Es un riesgo aceptado porque se asume que corre en una red interna.
  - El actor de los eventos se declara en el request y no se verifica.
  - Cualquiera con acceso a la red puede listar los emails de los clientes. Es un riesgo aceptado mientras la API sea interna, y hay que volver a decidirlo antes de exponerla fuera de esa red.
- **RNF-9 Tamaño:** ningún request de más de 64 KB se procesa.

## 7. Casos límite
- Un `offset` mayor que el total devuelve 200 con `items` vacío y el `total` real.
- Un listado con filtros que no coinciden con ningún ticket devuelve 200 con `items` vacío y `total` 0.
- `status=closed` y `status=in_progress` son filtros válidos; en esta fase siempre devuelven una lista vacía.
- Un `max_id` mayor que el id más alto existente es válido y no recorta nada.
- Sin `max_id`, la paginación por offset puede repetir tickets si se crean nuevos mientras se recorren las páginas; nunca saltea ninguno. Es una limitación conocida y por eso existe `max_id`.
- Crear dos tickets idénticos está permitido: son dos tickets distintos.
- Un emoji compuesto (por ejemplo 👨‍👩‍👧) cuenta varios caracteres en el límite de longitud.
- Con creaciones simultáneas, el orden de los `id` puede no coincidir exactamente con el de `created_at`. El listado ordena por `id`, así que el resultado es siempre estable.
- Un ajuste hacia atrás del reloj del servidor no altera el orden del listado, porque se ordena por `id`.

## 8. Fuera de alcance
- Asignar, responder, escalar, cerrar, SLA y reportes (fases 2 a 7).
- Las transiciones de estado, que define cada fase que las introduce.
- Editar o borrar tickets.
- Buscar por texto y filtrar por cliente o por categoría.
- Autenticación y usuarios.
- Notificaciones y adjuntos.
- Lista cerrada de categorías.
- Páginas de documentación para los `type` de error.
- Paginación por cursor.

## 9. Criterios de finalización
- Todos los criterios de aceptación tienen una prueba automatizada y pasan.
- El servicio se levanta con un solo comando y los datos sobreviven a un reinicio.
- La spec y el comportamiento coinciden; si algo cambió durante la implementación, la spec está actualizada.
- Las dudas abiertas están resueltas o diferidas de forma explícita.
- `main` queda funcionando y con todas las pruebas en verde (principio 10).

## 10. Dudas abiertas
No hay dudas abiertas.
