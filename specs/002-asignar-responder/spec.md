# MDA-2 — Asignar y responder

Este spec sigue [constitution.md](../../constitution.md). Describe el comportamiento. No elige stack.

## 1. Contexto

MDA-1 permite crear, obtener y listar tickets de soporte. Soporte necesita ahora asignar un ticket a un responsable y responderlo. Esta historia depende de MDA-1.

El ticket se asigna primero y se responde después. Un ticket admite una sola respuesta. La asignación se puede cambiar, y el ticket conserva el historial de asignaciones con fecha y hora. La respuesta se puede editar mientras el solicitante no haya contestado, queda constancia de cada edición y no se puede borrar.

Cerrar tickets (MDA-3), prioridad y vencimientos (MDA-4) y escalamiento (MDA-5) quedan fuera de esta historia.

## 2. Historias de usuario

Como soporte,
quiero asignar un ticket a un responsable,
para que quede claro quién lo atiende.

Como soporte,
quiero reasignar un ticket a otro responsable,
para cambiar quién lo atiende sin perder quién lo atendió antes.

Como soporte,
quiero responder un ticket asignado,
para dar respuesta al pedido registrado.

Como soporte,
quiero editar la respuesta mientras el solicitante no contestó,
para corregirla dejando constancia del cambio.

Origen: [MDA-2 Asignar y responder](../../README.md#mda-2-asignar-y-responder). El actor es soporte, según Martín, soporte y producto.

## 3. Criterios de aceptación

### Asignar

- R1. Cuando se solicita asignar un ticket existente a un responsable de la lista de responsables conocidos, el sistema deberá registrar a ese responsable como responsable actual del ticket.
- R2. Cuando el sistema registra una asignación, el sistema deberá guardar en el historial de asignaciones del ticket el responsable y la fecha y hora de la asignación.
- R3. Cuando se solicita asignar un ticket que ya tiene responsable, el sistema deberá reemplazar al responsable actual y conservar las asignaciones anteriores en el historial.
- R4. Si se solicita asignar un ticket que no existe, entonces el sistema deberá rechazar la asignación.
- R5. Si se solicita asignar un ticket a alguien que no está en la lista de responsables conocidos, o sin indicar responsable, entonces el sistema deberá rechazar la asignación sin modificar el ticket.

### Responder

- R6. Cuando se solicita responder un ticket asignado que todavía no tiene respuesta, el sistema deberá registrar esa respuesta en el ticket.
- R7. Si se solicita responder un ticket sin responsable, entonces el sistema deberá rechazar la respuesta sin modificar el ticket.
- R8. Si se solicita responder un ticket que ya tiene respuesta, entonces el sistema deberá rechazar la nueva respuesta sin modificar el ticket.
- R9. Si se solicita responder un ticket que no existe, entonces el sistema deberá rechazar la respuesta.
- R10. Si se solicita responder un ticket sin contenido de respuesta, entonces el sistema deberá rechazarla sin modificar el ticket.

### Editar la respuesta

- R11. Cuando se solicita editar la respuesta de un ticket mientras el solicitante no haya contestado, el sistema deberá reemplazar el contenido y registrar la fecha y hora de la edición.
- R12. Si se solicita editar la respuesta de un ticket después de que el solicitante contestó, entonces el sistema deberá rechazar la edición sin modificar la respuesta.
- R13. Si se solicita borrar la respuesta de un ticket, entonces el sistema deberá rechazar la solicitud.

### Consultar

- R14. Cuando se obtiene un ticket, el sistema deberá devolver su responsable actual y su historial de asignaciones con fecha y hora.
- R15. Cuando se obtiene un ticket respondido, el sistema deberá devolver su respuesta y, si fue editada, la constancia de la edición con su fecha y hora.

## 4. Fuera de alcance

- Cerrar tickets. Historia MDA-3.
- Prioridad y vencimientos. Historia MDA-4.
- Escalar tickets. Historia MDA-5.
- Marcar SLA vencidos. Historia MDA-6.
- Generar reportes operativos. Historia MDA-7.
- Autenticación, autorización, roles y permisos.
- Notificar al solicitante.
- Decisiones de stack. Están en [constitution.md](../../constitution.md).

## 5. Decisiones y preguntas abiertas

### Decisiones (2026-12-11)

- El responsable es una persona de una lista conocida. Criterios R1 y R5.
- Un ticket se puede reasignar, y se conserva el historial de asignaciones. Criterios R2, R3 y R14.
- Solo se responde un ticket asignado: primero se asigna y después se responde. Criterio R7.
- Un ticket admite una sola respuesta. Criterio R8.
- La asignación se registra con fecha y hora. Criterio R2.
- La respuesta se puede editar hasta que el solicitante contesta. Después de eso no se puede editar. Criterios R11 y R12.
- La respuesta no se puede borrar. Criterio R13.
- Una respuesta editada deja constancia de la edición, con su fecha y hora. Criterios R11 y R15.

### Preguntas abiertas

1. ¿Qué significa que el solicitante contestó (R11 y R12)? El sistema no registra hoy ninguna contestación del solicitante. Puede ser una operación nueva de MDA-2, el cierre del ticket de MDA-3 u otra cosa.
2. ¿De dónde sale la lista de responsables conocidos y quién la mantiene? Se propone que en MDA-2 la lista venga dada y que su gestión (alta y baja de responsables) quede fuera de alcance.
3. ¿Se registra la fecha y hora de cada edición de la respuesta o solo de la última? Se propone registrar cada una, igual que el historial de asignaciones.
4. ¿Se puede reasignar un ticket que ya tiene respuesta?

## 6. Trazabilidad

- Historia: [MDA-2 Asignar y responder](../../README.md#mda-2-asignar-y-responder).
- Identificador: MDA-2. El README no contiene una URL de Jira.
- Fase: [MDA-2 — Asignar y responder](../backlog.md). La casilla sigue en `[ ]`.
- Depende de: [MDA-1](../001-tickets/spec.md).
- Stakeholder: Martín, soporte y producto, según [README.md](../../README.md).
- Asignar y reasignar: criterios R1 a R5.
- Responder: criterios R6 a R10.
- Editar la respuesta: criterios R11 a R13.
- Consultar asignación y respuesta: criterios R14 y R15.
- Tests: no hay. Cada `R<n>` todavía no tiene un test. La fase no está cubierta.
