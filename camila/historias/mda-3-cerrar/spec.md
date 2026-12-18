# MDA-3 — Cerrar (finalizar) tickets (borrador)

Borrador de Cami para revisar con el grupo. Pasa a `specs/` cuando el equipo lo apruebe y las fases anteriores estén cerradas.

Este spec sigue mi [propuesta de constitución](../../proyecto/constitucion-propuesta.md). Describe el comportamiento. No elige stack, códigos de respuesta ni formato de error.

Historia: [MDA-3 Cerrar tickets](../../../README.md#mda-3-cerrar-tickets). Depende de MDA-2 ([borrador](../mda-2-asignar-responder/spec.md)) y de la historia Usuarios y roles.

## 1. Contexto

Con MDA-2, cada ticket tiene una persona asignada que le responde al cliente. Falta poder decir "esto está resuelto".

"Cerrar" y "finalizar" son lo mismo: el estado se llama `finalizado`. Un ticket finalizado no se esconde: sigue visible para todos, con su resolución.

Al finalizar, quien cierra escribe la **resolución final para el cliente**: qué se hizo y cómo quedó. Si el problema vuelve, el admin reabre el ticket y la misma persona lo retoma.

La fecha de finalización se guarda porque MDA-4 la usa para medir el SLA de resolución.

Audiencia: soporte y admin cierran; el admin reabre; operaciones consulta.

## 2. Historias de usuario

Como persona asignada,
quiero finalizar el ticket con una resolución para el cliente,
para dejar constancia de cómo se resolvió.

Como admin,
quiero finalizar un ticket aunque no sea mío,
para cerrar pedidos que quedaron resueltos sin cerrar.

Como admin,
quiero reabrir un ticket finalizado,
para que se vuelva a atender si el problema volvió.

## 3. Criterios de aceptación

### Finalizar

- R1. Cuando la persona asignada o un usuario admin finaliza un ticket `asignado` o `respondido` con una resolución no vacía después de recortar espacios, el sistema deberá pasar el ticket a `finalizado`.
- R2. Cuando se finaliza un ticket, el sistema deberá guardar la resolución, quién lo finalizó y la fecha y hora de finalización.
- R3. Si quien finaliza no es la persona asignada ni un usuario admin, entonces el sistema deberá rechazar la finalización sin cambiar el ticket.
- R4. Si la resolución queda vacía después de recortar espacios, entonces el sistema deberá rechazar la finalización sin cambiar el ticket.
- R5. Si el ticket está `abierto` o ya está `finalizado`, entonces el sistema deberá rechazar la finalización sin cambiar el ticket.

### Mientras está finalizado

- R6. Mientras un ticket esté `finalizado`, el sistema deberá rechazar asignarlo, reasignarlo, responderlo y escalarlo.

### Reabrir

- R7. Cuando un usuario admin reabre un ticket `finalizado` con un motivo no vacío, el sistema deberá pasarlo a `asignado` con la misma persona asignada.
- R8. Cuando se reabre un ticket, el sistema deberá agregar al historial quién lo reabrió, el motivo y la fecha y hora.
- R9. Si quien reabre no es un usuario admin, o el motivo queda vacío, entonces el sistema deberá rechazar la reapertura sin cambiar el ticket.

### Consultar

- R10. Cuando se obtiene un ticket finalizado, el sistema deberá devolver también su resolución, quién lo finalizó y cuándo.
- R11. Si se intenta finalizar o reabrir un ticket que no existe, entonces el sistema deberá indicar que el ticket no existe.

## 4. Fuera de alcance

- Enviarle la resolución al cliente por mail: historia Avisos por mail.
- Cierre automático de tickets sin actividad.
- Encuestas de satisfacción del cliente.
- Cómo afecta reabrir al SLA: MDA-4.
- Decisiones de stack: están en la constitución.

## 5. Preguntas abiertas

Respondidas por Cami (2026-12-11):

- Quién finaliza: la persona asignada o el admin (R1, R3).
- Qué se escribe al finalizar: la resolución final para el cliente (R1, R2).
- Reabrir: sí, solo el admin, y vuelve a `asignado` con la misma persona (R7, R9).
- Un ticket finalizado sigue visible para todos (contexto).

Propuestas mías, para confirmar con el grupo:

- Reabrir pide un motivo (R7, R9): así la persona que lo retoma sabe por qué volvió.

Siguen abiertas: ninguna.

## 6. Trazabilidad

- Historia: [MDA-3 Cerrar tickets](../../../README.md#mda-3-cerrar-tickets). El README no contiene una URL de Jira.
- Fase: MDA-3 de mi [propuesta de backlog](../../proyecto/backlog-propuesta.md). La casilla sigue en `[ ]`.
- Finalizar: R1 a R5. Mientras está finalizado: R6. Reabrir: R7 a R9. Consultar: R10 y R11.
- Tests: no hay. Este spec todavía no tiene plan ni tareas.
