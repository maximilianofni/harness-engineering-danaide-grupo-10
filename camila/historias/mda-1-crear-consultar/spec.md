# MDA-1 — Crear y consultar tickets

> **Copia de la propuesta de Cami (2026-12-11).** Es una foto del spec de MDA-1 con sus decisiones; no se actualiza sola. La versión del grupo, sin estos cambios, es [specs/001-tickets/spec.md](../../../specs/001-tickets/spec.md).

Este spec sigue [constitution.md](../../../constitution.md). Describe el comportamiento. No elige stack, formato de identificador, códigos de respuesta ni formato de error.

Historia: [MDA-1 Crear y consultar tickets](../../../README.md#mda-1-crear-y-consultar-tickets).

## 1. Contexto

Mesa de Ayuda necesita registrar pedidos de soporte y encontrarlos después. Es la primera fase del backlog y no depende de otra.

Soporte registra cada pedido como un ticket. Soporte y operaciones necesitan recuperar un ticket por su identificador, listar los tickets filtrando por prioridad, cliente y categoría, y buscar tickets por parte de su título.

Un ticket guarda: identificador, título, cliente, categoría, prioridad y descripción. Las prioridades válidas son `baja`, `media`, `alta` y `urgente`.

En esta fase la prioridad se registra y se usa para filtrar. Los vencimientos que dependen de la prioridad corresponden a MDA-4.

La audiencia de esta fase es soporte y operaciones. Los reportes de operaciones siguen en MDA-7. Ingeniería mantiene el sistema.

## 2. Historias de usuario

Como soporte,
quiero crear un ticket con título, cliente, categoría, prioridad y descripción,
para dejar registrado un pedido.

Como soporte u operaciones,
quiero obtener un ticket por su identificador,
para ver ese pedido completo.

Como soporte u operaciones,
quiero listar los tickets filtrando por prioridad, cliente y categoría,
para encontrar los que me importan.

Como soporte u operaciones,
quiero buscar tickets por parte de su título,
para encontrar un pedido sin conocer su identificador.

Origen: [MDA-1 Crear y consultar tickets](../../../README.md#mda-1-crear-y-consultar-tickets).

## 3. Criterios de aceptación

### Crear

- R1. Cuando se solicita crear un ticket con título, cliente, categoría y descripción no vacíos después de recortar espacios, y con prioridad `baja`, `media`, `alta` o `urgente`, el sistema deberá registrar el ticket.
- R2. Cuando el sistema registra un ticket, el sistema deberá devolverlo completo, con un identificador único asignado por el sistema.
- R3. Si falta título, cliente, categoría, prioridad o descripción, o alguno de esos textos queda vacío después de recortar espacios, entonces el sistema deberá rechazar la creación sin registrar el ticket.
- R4. Si la prioridad no es `baja`, `media`, `alta` ni `urgente`, entonces el sistema deberá rechazar la creación sin registrar el ticket.

### Obtener

- R5. Cuando se solicita obtener un ticket con un identificador que corresponde a un ticket registrado, el sistema deberá devolver ese ticket completo.
- R6. Si el identificador no corresponde a ningún ticket registrado, entonces el sistema deberá indicar que el ticket no existe.

### Listar y buscar

- R7. Cuando se solicita el listado sin filtros, el sistema deberá devolver todos los tickets, del más reciente al más antiguo, sin paginar.
- R8. Cuando se solicita el listado con filtro de prioridad, cliente, categoría o cualquier combinación de ellos, el sistema deberá devolver solo los tickets que cumplen a la vez cada filtro presente, comparando cliente y categoría sin distinguir mayúsculas de minúsculas, del más reciente al más antiguo.
- R9. Cuando se busca por un texto de título, con o sin filtros, el sistema deberá devolver los tickets cuyo título contiene ese texto, sin distinguir mayúsculas de minúsculas, y que cumplen cada filtro presente, del más reciente al más antiguo.
- R10. Si el filtro de prioridad no es `baja`, `media`, `alta` ni `urgente`, entonces el sistema deberá rechazar el listado.
- R11. Si ningún ticket cumple el listado o la búsqueda, entonces el sistema deberá devolver un listado vacío.

### Conservar

- R12. El sistema deberá conservar los tickets registrados después de un reinicio del sistema.

## 4. Fuera de alcance

- Asignar y responder tickets. Historia MDA-2.
- Cerrar tickets. Historia MDA-3.
- Vencimientos según la prioridad. Historia MDA-4.
- Escalar tickets. Historia MDA-5.
- Marcar SLA vencidos. Historia MDA-6.
- Reportes para operaciones. Historia MDA-7.
- Editar o borrar un ticket ya creado.
- Paginación del listado.
- Búsqueda por texto en campos que no sean el título.
- Autenticación, autorización, roles y permisos.
- Decisiones de stack. Están en [constitution.md](../../../constitution.md).

## 5. Preguntas abiertas

Respondidas por el equipo (Cami, 2026-12-10):

- Datos obligatorios para crear: título, cliente, categoría, prioridad y descripción (R1, R3).
- Prioridades válidas: `baja`, `media`, `alta` y `urgente` (R4).
- Qué devuelve la creación (Martín): el ticket completo, con su identificador (R2).
- Cómo se identifica un ticket: con un identificador único que asigna el sistema (R2, R5).
- Errores: faltan datos, se rechaza sin registrar; el ticket no existe, se indica; no hay resultados, listado vacío (R3, R6, R11).
- Listado: filtros por prioridad, cliente y categoría, del más reciente al más antiguo, sin paginar, y búsqueda por id y por título (R5, R7 a R9).
- Filtros de cliente y categoría: sin distinguir mayúsculas de minúsculas (R8).
- Buscador por título: se combina con los filtros (R9).
- Prioridades: la lista es fija y solo existen las cuatro definidas. Un filtro con otra prioridad se rechaza (R10). Cómo se elige la prioridad en pantalla (por ejemplo, con un select) es diseño de la interfaz, no de esta API.
- Conservar tras un reinicio (Lucía): sí (R12).
- Operaciones usa el listado de MDA-1 (Sofía): sí, además de los reportes de MDA-7.

Siguen abiertas: ninguna.

## 6. Trazabilidad

- Historia: [MDA-1 Crear y consultar tickets](../../../README.md#mda-1-crear-y-consultar-tickets). El README no contiene una URL de Jira.
- Fase: [MDA-1 — Crear y consultar tickets](../../../specs/backlog.md). La casilla sigue en `[ ]`.
- Crear: R1 a R4. Obtener: R5 y R6. Listar y buscar: R7 a R11. Conservar: R12.
- Tests: los tests de `tests/` cubren la versión anterior de este spec (R1 a R5 anteriores). Los ids cambiaron al cerrar las preguntas abiertas: hay que reescribir los tests y el plan contra estos criterios antes de cerrar la fase.
