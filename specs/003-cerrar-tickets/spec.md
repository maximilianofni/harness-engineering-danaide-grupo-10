# MDA-3 — Cerrar tickets

Este spec sigue [constitution.md](../../constitution.md). Describe el comportamiento. No elige stack.

## 1. Contexto

MDA-1 permite crear, obtener y listar tickets de soporte. MDA-2 permite asignarlos, responderlos y editar la respuesta. Soporte necesita ahora cerrar un ticket cuando el pedido quedó atendido. Esta historia depende de MDA-1 y MDA-2.

Solo se cierra un ticket que ya tiene respuesta. Al cerrarlo se elige un motivo de cierre de una lista fija y se puede agregar un comentario libre. El sistema registra la fecha y hora del cierre. La lista fija permite después medir qué motivos son más frecuentes (MDA-7). Un ticket cerrado no se puede reabrir. Después del cierre, la respuesta ya no se puede editar.

Prioridad y vencimientos (MDA-4), escalamiento (MDA-5), SLA vencidos (MDA-6) y reportes (MDA-7) quedan fuera de esta historia.

## 2. Historias de usuario

Como soporte,
quiero cerrar un ticket respondido eligiendo un motivo de una lista y, si hace falta, agregando un comentario,
para dejar constancia de que el pedido quedó atendido y por qué se cerró, de forma que después se pueda medir.

Como soporte,
quiero que un ticket cerrado no se pueda modificar ni reabrir,
para que el registro de lo atendido no cambie después del cierre.

Origen: [MDA-3 Cerrar tickets](../../README.md#mda-3-cerrar-tickets). El actor es soporte, según Martín, soporte y producto.

## 3. Criterios de aceptación

### Cerrar

- R1. Cuando se solicita cerrar un ticket respondido que no está cerrado, con un motivo de la lista de motivos de cierre, el sistema deberá marcar el ticket como cerrado y registrar ese motivo y, si se indica, el comentario de cierre.
- R2. Cuando el sistema cierra un ticket, el sistema deberá registrar la fecha y hora del cierre.
- R3. Si se solicita cerrar un ticket sin respuesta, entonces el sistema deberá rechazar el cierre sin modificar el ticket.
- R4. Si se solicita cerrar un ticket que ya está cerrado, entonces el sistema deberá rechazar el cierre sin modificar el ticket.
- R5. Si se solicita cerrar un ticket que no existe, entonces el sistema deberá rechazar el cierre.
- R6. Si se solicita cerrar un ticket sin motivo de cierre, o con un motivo que no está en la lista de motivos de cierre, entonces el sistema deberá rechazar el cierre sin modificar el ticket.

### Después del cierre

- R7. Si se solicita editar la respuesta de un ticket cerrado, entonces el sistema deberá rechazar la edición sin modificar la respuesta.
- R8. Si se solicita reabrir un ticket cerrado, entonces el sistema deberá rechazar la solicitud sin modificar el ticket.

### Consultar

- R9. Cuando se obtiene un ticket, el sistema deberá devolver si está abierto o cerrado y, si está cerrado, el motivo, el comentario si lo tiene, y la fecha y hora del cierre.

## 4. Fuera de alcance

- Reabrir tickets cerrados. No está permitido (R8).
- Cerrar tickets sin respuesta, por ejemplo duplicados o pedidos inválidos.
- Dar de alta o de baja motivos en la lista de motivos de cierre. En MDA-3 la lista viene dada por configuración, igual que la de responsables en MDA-2.
- Métricas de motivos de cierre. Historia MDA-7.
- Auditoría completa de movimientos: quién hizo cada acción y el historial de todas las ediciones. Necesita definir antes la autenticación. Queda como pendiente para que el grupo la plantee como historia aparte.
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
- El cierre lleva un motivo obligatorio, elegido de una lista fija. Criterios R1, R6 y R9. Decisión del 2026-12-16: la lista fija permite medir los motivos más frecuentes.
- El cierre admite un comentario libre opcional. Criterios R1 y R9.
- La lista de motivos viene dada por configuración. Ejemplo, a validar por el grupo: resuelto, duplicado, no reproducible, sin respuesta del solicitante, fuera de alcance.
- El cierre se registra con fecha y hora. Criterios R2 y R9.
- La respuesta se puede editar hasta que el ticket se cierra. Criterio R7. Viene de [MDA-2](../002-asignar-responder/spec.md), sección 4.
- Un ticket cerrado ya tiene respuesta. Por eso las reglas de MDA-2 ya impiden reasignarlo (MDA-2 R4) y volver a responderlo (MDA-2 R9). MDA-3 no agrega criterios para eso; los tests de MDA-3 lo confirman sobre un ticket cerrado.

### Preguntas abiertas

- Los nombres definitivos de la lista de motivos. **A validar por el grupo.** No cambian los criterios: la lista se configura.
- El tratamiento del comentario (largo máximo, comentario en blanco) se resuelve en el plan como decisión técnica, a revisar por el grupo.

## 6. Trazabilidad

- Historia: [MDA-3 Cerrar tickets](../../README.md#mda-3-cerrar-tickets).
- Identificador: MDA-3. El README no contiene una URL de Jira.
- Fase: [MDA-3 — Cerrar tickets](../backlog.md). La casilla sigue en `[ ]`.
- Depende de: [MDA-1](../001-tickets/spec.md) y [MDA-2](../002-asignar-responder/spec.md).
- Stakeholder: Martín, soporte y producto, según [README.md](../../README.md).
- Cerrar: criterios R1 a R6.
- Después del cierre: criterios R7 y R8.
- Consultar el cierre: criterio R9.
- Tests: cada `R<n>` tiene al menos un test. Detalle en [pr.md](pr.md#trazabilidad).
  - R1 a R6: [tests/test_mda3_cerrar.py](../../tests/test_mda3_cerrar.py).
  - R7 y R8: [tests/test_mda3_despues_del_cierre.py](../../tests/test_mda3_despues_del_cierre.py).
  - Tests de R9: [tests/test_mda3_t1_base.py](../../tests/test_mda3_t1_base.py) y [tests/test_mda3_cerrar.py](../../tests/test_mda3_cerrar.py).
