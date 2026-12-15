# MDA-2 — Asignar y responder

Este spec sigue [constitution.md](../../constitution.md). Describe el comportamiento. No elige stack.

## 1. Contexto

MDA-1 permite crear, obtener y listar tickets de soporte. Soporte necesita ahora asignar un ticket a un responsable y responderlo. Esta historia depende de MDA-1.

El ticket se asigna primero y se responde después. Un ticket admite una sola respuesta. Mientras no tenga respuesta, el ticket se puede reasignar, y conserva el historial de asignaciones con fecha y hora. La respuesta se puede editar hasta que el ticket se cierra, queda constancia de la última edición y no se puede borrar.

Cerrar tickets (MDA-3), prioridad y vencimientos (MDA-4) y escalamiento (MDA-5) quedan fuera de esta historia.

## 2. Historias de usuario

Como soporte,
quiero asignar un ticket a un responsable,
para que quede claro quién lo atiende.

Como soporte,
quiero reasignar un ticket que todavía no tiene respuesta,
para cambiar quién lo atiende sin perder quién lo atendió antes.

Como soporte,
quiero responder un ticket asignado,
para dar respuesta al pedido registrado.

Como soporte,
quiero editar la respuesta mientras el ticket no está cerrado,
para corregirla dejando constancia del cambio.

Origen: [MDA-2 Asignar y responder](../../README.md#mda-2-asignar-y-responder). El actor es soporte, según Martín, soporte y producto.

## 3. Criterios de aceptación

### Asignar

- R1. Cuando se solicita asignar un ticket existente sin responsable a un responsable de la lista de responsables conocidos, el sistema deberá registrar a ese responsable como responsable actual del ticket.
- R2. Cuando el sistema registra una asignación, el sistema deberá guardar en el historial de asignaciones del ticket el responsable y la fecha y hora de la asignación.
- R3. Cuando se solicita asignar un ticket que ya tiene responsable y todavía no tiene respuesta, el sistema deberá reemplazar al responsable actual y conservar las asignaciones anteriores en el historial.
- R4. Si se solicita asignar un ticket que ya tiene respuesta, entonces el sistema deberá rechazar la asignación sin modificar el ticket.
- R5. Si se solicita asignar un ticket que no existe, entonces el sistema deberá rechazar la asignación.
- R6. Si se solicita asignar un ticket a alguien que no está en la lista de responsables conocidos, o sin indicar responsable, entonces el sistema deberá rechazar la asignación sin modificar el ticket.

### Responder

- R7. Cuando se solicita responder un ticket asignado que todavía no tiene respuesta, el sistema deberá registrar esa respuesta en el ticket.
- R8. Si se solicita responder un ticket sin responsable, entonces el sistema deberá rechazar la respuesta sin modificar el ticket.
- R9. Si se solicita responder un ticket que ya tiene respuesta, entonces el sistema deberá rechazar la nueva respuesta sin modificar el ticket.
- R10. Si se solicita responder un ticket que no existe, entonces el sistema deberá rechazar la respuesta.
- R11. Si se solicita responder un ticket sin contenido de respuesta, entonces el sistema deberá rechazarla sin modificar el ticket.

### Editar la respuesta

- R12. Cuando se solicita editar la respuesta de un ticket que no está cerrado, el sistema deberá reemplazar el contenido y registrar la fecha y hora de esa edición en lugar de la de una edición anterior.
- R13. Si se solicita borrar la respuesta de un ticket, entonces el sistema deberá rechazar la solicitud.

### Consultar

- R14. Cuando se obtiene un ticket, el sistema deberá devolver su responsable actual y su historial de asignaciones con fecha y hora.
- R15. Cuando se obtiene un ticket respondido, el sistema deberá devolver su respuesta y, si fue editada, la fecha y hora de la última edición.

## 4. Fuera de alcance

- Cerrar tickets. Historia MDA-3.
- Rechazar la edición de la respuesta de un ticket cerrado. Se especifica en MDA-3, porque en MDA-2 todavía no existen tickets cerrados.
- Dar de alta o de baja responsables en la lista de responsables conocidos. En MDA-2 la lista viene dada por configuración.
- Prioridad y vencimientos. Historia MDA-4.
- Escalar tickets. Historia MDA-5.
- Marcar SLA vencidos. Historia MDA-6.
- Generar reportes operativos. Historia MDA-7.
- Autenticación, autorización, roles y permisos.
- Notificar al solicitante.
- Decisiones de stack. Están en [constitution.md](../../constitution.md).

## 5. Decisiones y preguntas abiertas

### Decisiones (2026-12-11)

- El responsable es una persona de una lista conocida. Criterios R1 y R6.
- La lista de responsables viene dada por configuración. Su gestión queda fuera de MDA-2.
- Un ticket se puede reasignar mientras no tenga respuesta, y se conserva el historial de asignaciones. Criterios R2, R3, R4 y R14.
- Solo se responde un ticket asignado: primero se asigna y después se responde. Criterio R8.
- Un ticket admite una sola respuesta. Criterio R9.
- La asignación se registra con fecha y hora. Criterio R2.
- La respuesta se puede editar hasta que el ticket se cierra. Criterio R12. El rechazo después del cierre se especifica en MDA-3.
- De las ediciones se guarda solo la fecha y hora de la última. Criterios R12 y R15.
- La respuesta no se puede borrar. Criterio R13.

### Preguntas abiertas

No quedan preguntas abiertas.

## 6. Trazabilidad

- Historia: [MDA-2 Asignar y responder](../../README.md#mda-2-asignar-y-responder).
- Identificador: MDA-2. El README no contiene una URL de Jira.
- Fase: [MDA-2 — Asignar y responder](../backlog.md). La casilla sigue en `[ ]`.
- Depende de: [MDA-1](../001-tickets/spec.md).
- Stakeholder: Martín, soporte y producto, según [README.md](../../README.md).
- Asignar y reasignar: criterios R1 a R6.
- Responder: criterios R7 a R11.
- Editar la respuesta: criterios R12 y R13.
- Consultar asignación y respuesta: criterios R14 y R15.
- Tests: cada `R<n>` tiene al menos un test. Detalle en [pr.md](pr.md#trazabilidad).
  - R1 a R6: [tests/test_mda2_asignar.py](../../tests/test_mda2_asignar.py).
  - R7 a R11: [tests/test_mda2_responder.py](../../tests/test_mda2_responder.py).
  - R12 y R13: [tests/test_mda2_editar.py](../../tests/test_mda2_editar.py).
  - R14 y R15: en los tres archivos anteriores y en [tests/test_mda2_t1_base.py](../../tests/test_mda2_t1_base.py).
