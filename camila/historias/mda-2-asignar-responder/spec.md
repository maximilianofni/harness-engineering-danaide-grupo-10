# MDA-2 — Asignar y responder tickets (borrador)

Borrador de Cami para revisar con el grupo. No reemplaza a `specs/`: pasa a `specs/002-asignar-responder/` cuando el equipo lo apruebe y MDA-1 esté cerrada.

Este spec sigue mi [propuesta de constitución](../../proyecto/constitucion-propuesta.md), que suma usuarios, roles y estados del ticket. Describe el comportamiento. No elige stack, códigos de respuesta ni formato de error.

Historia: [MDA-2 Asignar y responder](../../../README.md#mda-2-asignar-y-responder). Depende de MDA-1, según [mi propuesta del spec](../mda-1-crear-consultar/spec.md), y de la historia nueva **Usuarios y roles** de mi [propuesta de backlog](../../proyecto/backlog-propuesta.md).

## 1. Contexto

Con MDA-1, soporte registra pedidos y los encuentra. Falta que cada pedido tenga a alguien a cargo y que esa persona le conteste al cliente. Hoy un ticket no dice quién lo atiende ni si ya tuvo respuesta.

Esta historia usa lo que trae **Usuarios y roles**: cada persona entra con su usuario, y tiene uno de dos roles:

- **admin**, que da de alta y mantiene a las personas de soporte;
- **soporte**, las personas a las que se les asignan tickets.

Esta historia agrega tres cosas al ticket:

- **Persona asignada**, siempre una persona con rol soporte. Los tickets nuevos los asigna el admin. Después, el admin puede reasignar cualquier ticket, y una persona de soporte puede reasignar solo los tickets que tiene asignados. Cada cambio queda en un historial.
- **Respuestas al cliente**, que solo escribe la persona asignada. Cuentan cómo avanza el ticket y qué se hizo para resolverlo. Cada una guarda su autor y su fecha y hora.
- **Estado**, que muestra en qué punto está el ticket: `abierto`, `asignado`, `respondido` y `finalizado`. Esta historia usa los tres primeros. `finalizado` corresponde a MDA-3.

Un ticket nunca se esconde: todas las personas ven todos los tickets con su estado y su persona asignada. Cuando se resuelve, se ve como `finalizado` (MDA-3).

La fecha y hora de la primera respuesta se guarda porque MDA-4 la necesita para medir el SLA de primera respuesta.

Audiencia: el admin asigna y reasigna; soporte reasigna lo suyo y responde; operaciones consulta quién tiene cada ticket.

## 2. Historias de usuario

Como admin,
quiero asignar cada ticket que llega a una persona de soporte,
para que quede claro quién lo atiende.

Como admin, o como la persona de soporte que tiene el ticket,
quiero reasignarlo a otra persona de soporte,
para que el pedido no quede frenado si quien lo tenía no puede seguir.

Como persona asignada,
quiero responderle al cliente cómo avanza el ticket y qué se resolvió,
para que el cliente sepa en qué está su pedido.

Como soporte u operaciones,
quiero ver el estado, la persona asignada, las respuestas y el historial de un ticket,
para saber en qué punto está.

## 3. Criterios de aceptación

### Estado inicial

- R1. Cuando el sistema registra un ticket nuevo, el sistema deberá dejarlo en estado `abierto` y sin persona asignada.

### Asignar y reasignar

- R2. Cuando un usuario admin asigna un ticket `abierto` a una persona con rol soporte, el sistema deberá registrar a esa persona como asignada y pasar el ticket a `asignado`.
- R3. Cuando un usuario admin, o la persona asignada al ticket, reasigna un ticket `asignado` o `respondido` a otra persona con rol soporte, el sistema deberá registrar a la persona nueva como asignada y dejar el ticket en `asignado`.
- R4. Cuando se asigna o se reasigna un ticket, el sistema deberá agregar al historial del ticket quién hizo el cambio, la persona anterior, la persona nueva y la fecha y hora.
- R5. Si la persona indicada no existe o no tiene rol soporte, o si quien asigna no es admin ni la persona asignada al ticket, entonces el sistema deberá rechazar la asignación sin cambiar el ticket.

### Responder

- R6. Cuando la persona asignada responde un ticket con un texto no vacío después de recortar espacios, el sistema deberá agregar la respuesta al ticket con su autor y su fecha y hora.
- R7. Cuando la persona asignada responde un ticket `asignado`, el sistema deberá pasar el ticket a `respondido`.
- R8. Cuando el sistema registra la primera respuesta de un ticket, el sistema deberá guardar la fecha y hora de esa primera respuesta.
- R9. Si quien responde no es la persona asignada, o el ticket no tiene persona asignada, entonces el sistema deberá rechazar la respuesta sin registrarla.
- R10. Si el texto de la respuesta queda vacío después de recortar espacios, entonces el sistema deberá rechazar la respuesta sin registrarla.

### Consultar

- R11. Cuando se obtiene un ticket, el sistema deberá devolver también su estado, la persona asignada, las respuestas en orden cronológico y el historial de asignaciones.
- R12. Si se intenta asignar o responder un ticket que no existe, entonces el sistema deberá indicar que el ticket no existe.

## 4. Fuera de alcance

- Iniciar sesión, y dar de alta, editar o dar de baja usuarios. Historia nueva **Usuarios y roles**.
- Avisar por mail a la persona asignada o al cliente. Historia nueva **Avisos por mail**.
- Finalizar un ticket y escribir su resolución final. Historia MDA-3.
- Vencimientos y SLA. Historias MDA-4 y MDA-6 (esta historia solo guarda la fecha de primera respuesta).
- Escalar de nivel. Historia MDA-5.
- Editar o borrar respuestas, y adjuntar archivos.
- Decisiones de stack. Están en la constitución.

## 5. Preguntas abiertas

Respondidas por Cami (2026-12-11):

- A quién se asigna: a una persona con rol soporte (R2, R5).
- Quién asigna: solo el admin asigna los tickets que llegan (R2). Una persona de soporte no se asigna tickets (R5).
- Quién reasigna: el admin, cualquier ticket; una persona de soporte, solo los que tiene asignados (R3, R5).
- Reasignar: sí, con registro de quién hizo el cambio, quién lo tenía, quién lo tiene y cuándo (R3, R4).
- Reasignar un ticket ya respondido: vuelve a `asignado`, para que la persona nueva sepa que le toca contestar (R3). Cuando la persona nueva responde, pasa otra vez a `respondido` (R7).
- Quién responde: solo la persona asignada. El sistema lo sabe porque cada persona entra con su usuario (R6, R9).
- Para quién es la respuesta: para el cliente. Cuenta cómo avanza el ticket y qué se hizo. El cuadro de respuesta es el espacio donde la persona asignada escribe ese detalle (R6).
- "Para que no aparezca para otro usuario": no hace falta esconder tickets, porque nadie se asigna un ticket a sí mismo y todos ven a quién está asignado. Un ticket resuelto se ve como `finalizado` (MDA-3).
- Lista de personas de soporte: la mantiene el admin (historia Usuarios y roles).
- Login y mail: van como historias nuevas, antes y después de MDA-2.

Siguen abiertas: ninguna de esta historia. Para el grupo quedan:

1. Aprobar los cambios de mi [propuesta de constitución](../../proyecto/constitucion-propuesta.md) (usuarios, roles, estados y mail).
2. Escribir los specs de **Usuarios y roles** y de **Avisos por mail**.
3. En MDA-3: que al finalizar, la persona asignada escriba la resolución final para el cliente.

## 6. Trazabilidad

- Historia: [MDA-2 Asignar y responder](../../../README.md#mda-2-asignar-y-responder). El README no contiene una URL de Jira.
- Fase: MDA-2 de mi [propuesta de backlog](../../proyecto/backlog-propuesta.md). La casilla sigue en `[ ]`.
- Estado inicial: R1. Asignar y reasignar: R2 a R5. Responder: R6 a R10. Consultar: R11 y R12.
- R1 cambia lo que hace MDA-1 al crear (hoy el ticket no tiene estado): hay que acordarlo con el equipo antes del plan.
- Tests: no hay. Este spec todavía no tiene plan ni tareas.
