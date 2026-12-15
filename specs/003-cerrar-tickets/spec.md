# MDA-3 — Cerrar tickets

Este spec sigue [constitution.md](../../constitution.md). Describe el comportamiento. No elige stack.

## 1. Contexto

MDA-1 permite crear, obtener y listar tickets de soporte. MDA-2 permite asignarlos, responderlos y editar la respuesta. Soporte necesita ahora cerrar un ticket cuando el pedido quedó atendido. Esta historia depende de MDA-1 y MDA-2.

Solo se cierra un ticket que ya tiene respuesta. Al cerrarlo se indica un motivo de cierre, y el sistema registra la fecha y hora del cierre. Un ticket cerrado no se puede reabrir. Después del cierre, la respuesta ya no se puede editar.

Prioridad y vencimientos (MDA-4), escalamiento (MDA-5), SLA vencidos (MDA-6) y reportes (MDA-7) quedan fuera de esta historia.

## 2. Historias de usuario

Como soporte,
quiero cerrar un ticket respondido indicando el motivo,
para dejar constancia de que el pedido quedó atendido y por qué se cerró.

Como soporte,
quiero que un ticket cerrado no se pueda modificar ni reabrir,
para que el registro de lo atendido no cambie después del cierre.

Origen: [MDA-3 Cerrar tickets](../../README.md#mda-3-cerrar-tickets). El actor es soporte, según Martín, soporte y producto.

## 3. Criterios de aceptación

### Cerrar

- R1. Cuando se solicita cerrar, con un motivo de cierre, un ticket respondido que no está cerrado, el sistema deberá marcar el ticket como cerrado y registrar ese motivo.
- R2. Cuando el sistema cierra un ticket, el sistema deberá registrar la fecha y hora del cierre.
- R3. Si se solicita cerrar un ticket sin respuesta, entonces el sistema deberá rechazar el cierre sin modificar el ticket.
- R4. Si se solicita cerrar un ticket que ya está cerrado, entonces el sistema deberá rechazar el cierre sin modificar el ticket.
- R5. Si se solicita cerrar un ticket que no existe, entonces el sistema deberá rechazar el cierre.
- R6. Si se solicita cerrar un ticket sin motivo de cierre, entonces el sistema deberá rechazar el cierre sin modificar el ticket.

### Después del cierre

- R7. Si se solicita editar la respuesta de un ticket cerrado, entonces el sistema deberá rechazar la edición sin modificar la respuesta.
- R8. Si se solicita reabrir un ticket cerrado, entonces el sistema deberá rechazar la solicitud sin modificar el ticket.

### Consultar

- R9. Cuando se obtiene un ticket, el sistema deberá devolver si está abierto o cerrado y, si está cerrado, el motivo y la fecha y hora del cierre.

## 4. Fuera de alcance

- Reabrir tickets cerrados. No está permitido (R8).
- Cerrar tickets sin respuesta, por ejemplo duplicados o pedidos inválidos.
- Una lista fija de motivos de cierre. En MDA-3 el motivo es texto libre.
- Prioridad y vencimientos. Historia MDA-4.
- Escalar tickets. Historia MDA-5.
- Marcar SLA vencidos. Historia MDA-6.
- Generar reportes operativos. Historia MDA-7.
- Autenticación, autorización, roles y permisos. No se registra quién cierra.
- Notificar al solicitante.
- Decisiones de stack. Están en [constitution.md](../../constitution.md).

## 5. Decisiones y preguntas abiertas

### Decisiones (2026-12-15)

- Solo se cierra un ticket respondido. Criterios R1 y R3.
- Un ticket cerrado no se puede reabrir. Criterios R4 y R8.
- El cierre lleva un motivo de cierre obligatorio. Criterios R1, R6 y R9.
- El cierre se registra con fecha y hora. Criterios R2 y R9.
- La respuesta se puede editar hasta que el ticket se cierra. Criterio R7. Viene de [MDA-2](../002-asignar-responder/spec.md), sección 4.
- Un ticket cerrado ya tiene respuesta. Por eso las reglas de MDA-2 ya impiden reasignarlo (MDA-2 R4) y volver a responderlo (MDA-2 R9). MDA-3 no agrega criterios para eso; los tests de MDA-3 lo confirman sobre un ticket cerrado.

### Preguntas abiertas

No quedan preguntas abiertas de negocio. El formato del motivo (largo máximo, lista fija o texto libre) se resuelve en el plan como decisión técnica, a revisar por el grupo.

## 6. Trazabilidad

- Historia: [MDA-3 Cerrar tickets](../../README.md#mda-3-cerrar-tickets).
- Identificador: MDA-3. El README no contiene una URL de Jira.
- Fase: [MDA-3 — Cerrar tickets](../backlog.md). La casilla sigue en `[ ]`.
- Depende de: [MDA-1](../001-tickets/spec.md) y [MDA-2](../002-asignar-responder/spec.md).
- Stakeholder: Martín, soporte y producto, según [README.md](../../README.md).
- Cerrar: criterios R1 a R6.
- Después del cierre: criterios R7 y R8.
- Consultar el cierre: criterio R9.
- Tests: cada `R<n>` tendrá al menos un test. Se enlazan al implementar.
