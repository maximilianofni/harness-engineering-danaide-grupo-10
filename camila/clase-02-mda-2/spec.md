# MDA-2 — Asignar y responder tickets (borrador)

Borrador de Cami para revisar con el grupo. No reemplaza a `specs/`: pasa a `specs/002-asignar-responder/` cuando el equipo lo apruebe y MDA-1 esté cerrada.

Este spec sigue [constitution.md](../../constitution.md). Describe el comportamiento. No elige stack, códigos de respuesta ni formato de error.

Historia: [MDA-2 Asignar y responder](../../README.md#mda-2-asignar-y-responder). Depende de MDA-1, según [mi propuesta del spec](../clase-01-mda-1/spec.md).

## 1. Contexto

Con MDA-1, soporte registra pedidos y los encuentra. Falta que cada pedido tenga a alguien a cargo y que esa persona conteste. Hoy un ticket no dice quién lo atiende ni si ya tuvo respuesta.

Esta historia agrega tres cosas al ticket:

- **Persona asignada**, elegida de una lista fija de personas de soporte. Se puede reasignar, y cada cambio queda en un historial.
- **Respuestas**, que solo escribe la persona asignada. Cada una guarda su autor y su fecha y hora.
- **Estado**, que muestra en qué punto está el ticket: `abierto`, `asignado`, `respondido` y `finalizado`. Esta historia usa los tres primeros. `finalizado` corresponde a MDA-3.

La fecha y hora de la primera respuesta se guarda porque MDA-4 la necesita para medir el SLA de primera respuesta.

Audiencia: soporte asigna y responde; operaciones consulta quién tiene cada ticket.

## 2. Historias de usuario

Como soporte,
quiero asignar un ticket a una persona de la lista de soporte,
para que quede claro quién lo atiende.

Como soporte,
quiero reasignar un ticket a otra persona,
para que el pedido no quede frenado si quien lo tenía no puede seguir.

Como persona asignada,
quiero responder el ticket,
para dejar registrada la atención del pedido.

Como soporte u operaciones,
quiero ver el estado, la persona asignada, las respuestas y el historial de un ticket,
para saber en qué punto está.

## 3. Criterios de aceptación

### Estado inicial

- R1. Cuando el sistema registra un ticket nuevo, el sistema deberá dejarlo en estado `abierto` y sin persona asignada.

### Asignar y reasignar

- R2. Cuando se asigna un ticket `abierto` a una persona de la lista de soporte, el sistema deberá registrar a esa persona como asignada y pasar el ticket a `asignado`.
- R3. Cuando se reasigna un ticket `asignado` o `respondido` a otra persona de la lista de soporte, el sistema deberá cambiar la persona asignada sin cambiar el estado.
- R4. Cuando se asigna o se reasigna un ticket, el sistema deberá agregar al historial del ticket la persona anterior, la persona nueva y la fecha y hora del cambio.
- R5. Si la persona indicada no está en la lista de soporte, entonces el sistema deberá rechazar la asignación sin cambiar el ticket.

### Responder

- R6. Cuando la persona asignada responde un ticket con un texto no vacío después de recortar espacios, el sistema deberá agregar la respuesta al ticket con su autor y su fecha y hora.
- R7. Cuando el sistema registra la primera respuesta de un ticket, el sistema deberá pasar el ticket a `respondido`.
- R8. Cuando el sistema registra la primera respuesta de un ticket, el sistema deberá guardar la fecha y hora de esa primera respuesta.
- R9. Si quien responde no es la persona asignada, o el ticket no tiene persona asignada, entonces el sistema deberá rechazar la respuesta sin registrarla.
- R10. Si el texto de la respuesta queda vacío después de recortar espacios, entonces el sistema deberá rechazar la respuesta sin registrarla.

### Consultar

- R11. Cuando se obtiene un ticket, el sistema deberá devolver también su estado, la persona asignada, las respuestas en orden cronológico y el historial de asignaciones.
- R12. Si se intenta asignar o responder un ticket que no existe, entonces el sistema deberá indicar que el ticket no existe.

## 4. Fuera de alcance

- Finalizar o cerrar un ticket, y qué pasa con un ticket `finalizado`. Historia MDA-3.
- Vencimientos y SLA. Historias MDA-4 y MDA-6 (esta historia solo guarda la fecha de primera respuesta).
- Escalar de nivel. Historia MDA-5.
- Alta, baja y edición de la lista de personas de soporte.
- Enviar la respuesta al cliente por correo u otro canal: el encargo no pide integraciones.
- Editar o borrar respuestas, y adjuntar archivos.
- Autenticación, roles y permisos.
- Decisiones de stack. Están en [constitution.md](../../constitution.md).

## 5. Preguntas abiertas

Respondidas por el equipo (Cami, 2026-12-11):

- A quién se asigna: a una persona de una lista fija de soporte (R2, R5).
- Reasignar: sí, con registro de quién lo tenía, quién lo tiene y cuándo (R3, R4).
- Quién responde: solo la persona asignada (R6, R9).
- Estados: `abierto`, `asignado`, `respondido` y `finalizado` (R1, R2, R7; `finalizado` en MDA-3).

Siguen abiertas, hay que resolverlas antes del plan:

1. **Quién es quién sin login.** La constitución dice que no hay autenticación. Sin ella, el sistema solo puede comparar el nombre que se informa al responder con el de la persona asignada: cualquiera podría escribir otro nombre. ¿Se acepta así en esta fase, o se sube a la constitución la necesidad de identificar a las personas? Decide el equipo (Lucía).
2. **"Finalizado, para que no aparezca para otro usuario".** ¿Qué no tiene que aparecer y para quién? Puede ser: (a) un ticket finalizado sale del listado de trabajo de todos; o (b) un ticket asignado deja de aparecer como disponible para el resto. La opción (a) es de MDA-3; la (b) cambia el listado de MDA-1.
3. **La lista de personas de soporte.** ¿Quién la carga y la mantiene? Propuesta: en esta fase es una lista fija de nombres sintéticos, cargada por configuración, y su mantenimiento pasa a una historia nueva del backlog.
4. **Reasignar un ticket respondido.** R3 lo deja `respondido`. ¿Debería volver a `asignado` para que la nueva persona sepa que le toca contestar?
5. **Respuesta o nota interna.** ¿La respuesta es lo que se le contesta al cliente, o una nota de trabajo del equipo? Cambia el texto de la interfaz y, más adelante, si hace falta enviarla.

## 6. Trazabilidad

- Historia: [MDA-2 Asignar y responder](../../README.md#mda-2-asignar-y-responder). El README no contiene una URL de Jira.
- Fase: Fase 2 de [specs/backlog.md](../../specs/backlog.md). La casilla sigue en `[ ]`.
- Estado inicial: R1. Asignar y reasignar: R2 a R5. Responder: R6 a R10. Consultar: R11 y R12.
- R1 cambia lo que hace MDA-1 al crear (hoy el ticket no tiene estado): hay que acordarlo con el equipo antes del plan.
- Tests: no hay. Este spec todavía no tiene plan ni tareas.
