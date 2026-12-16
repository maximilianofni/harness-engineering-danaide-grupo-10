# MDA-4 — SLA por prioridad

Este spec sigue [constitution.md](../../constitution.md). Describe el comportamiento. No elige stack.

## 1. Contexto

MDA-1 a MDA-3 permiten crear, consultar, asignar, responder y cerrar tickets. Los stakeholders piden ahora vencimientos según la prioridad: cada ticket tiene una prioridad, y su prioridad define el plazo que tiene soporte para responderlo. Esta historia depende de MDA-1 a MDA-3.

Las prioridades son baja, media, alta y crítica. La prioridad es obligatoria al crear un ticket. El vencimiento es la fecha y hora de creación más el plazo de la prioridad, en horas corridas. La prioridad se puede cambiar mientras el ticket no tenga respuesta, y entonces el vencimiento se recalcula desde la creación.

Los plazos vienen configurados por defecto (crítica 4 h, alta 8 h, media 24 h, baja 72 h) y se pueden consultar y modificar en un apartado de configuración.

Marcar los tickets vencidos y escalarlos (MDA-6), los niveles de escalamiento (MDA-5) y los reportes (MDA-7) quedan fuera de esta historia.

## 2. Historias de usuario

Como soporte,
quiero indicar la prioridad de cada ticket al crearlo,
para saber hasta cuándo tengo para responderlo.

Como soporte,
quiero cambiar la prioridad de un ticket que todavía no tiene respuesta,
para corregirla y que el vencimiento se ajuste.

Como operaciones,
quiero consultar y modificar el plazo de cada prioridad,
para ajustar los SLA sin cambiar el sistema.

Origen: [MDA-4 SLA por prioridad](../../README.md#mda-4-sla-por-prioridad). Los actores son soporte (Martín) y operaciones (Sofía), según [README.md](../../README.md).

## 3. Criterios de aceptación

### Prioridad al crear

- R1. Cuando se crea un ticket con una prioridad de la lista de prioridades, el sistema deberá registrar esa prioridad en el ticket.
- R2. Si se solicita crear un ticket sin prioridad, o con una prioridad que no está en la lista de prioridades, entonces el sistema deberá rechazar la creación sin crear el ticket.
- R3. Cuando se crea un ticket, el sistema deberá registrar la fecha y hora de creación y calcular su vencimiento como la fecha y hora de creación más el plazo vigente de su prioridad, en horas corridas.

### Cambiar la prioridad

- R4. Cuando se solicita cambiar la prioridad de un ticket sin respuesta a una prioridad de la lista, el sistema deberá registrar la nueva prioridad y recalcular el vencimiento desde la fecha y hora de creación con el plazo vigente de la nueva prioridad.
- R5. Si se solicita cambiar la prioridad de un ticket que ya tiene respuesta, entonces el sistema deberá rechazar el cambio sin modificar el ticket.
- R6. Si se solicita cambiar la prioridad de un ticket que no existe, entonces el sistema deberá rechazar el cambio.
- R7. Si se solicita cambiar la prioridad de un ticket sin indicar prioridad, o a una prioridad que no está en la lista, entonces el sistema deberá rechazar el cambio sin modificar el ticket.

### Configuración de plazos

- R8. Mientras no se haya modificado el plazo de una prioridad, el sistema deberá usar su plazo por defecto: crítica 4 horas, alta 8 horas, media 24 horas y baja 72 horas.
- R9. Cuando se consultan los plazos, el sistema deberá devolver el plazo vigente en horas de cada prioridad.
- R10. Cuando se solicita modificar el plazo de una prioridad de la lista con un número entero de horas mayor que cero, el sistema deberá registrar ese plazo como plazo vigente de la prioridad.
- R11. Si se solicita modificar el plazo de una prioridad que no está en la lista, o con un valor que no es un número entero de horas mayor que cero, entonces el sistema deberá rechazar la modificación sin cambiar ningún plazo.
- R12. Cuando se modifica el plazo de una prioridad, el sistema deberá mantener el vencimiento ya calculado de los tickets existentes.

### Consultar

- R13. Cuando se obtiene un ticket, el sistema deberá devolver su prioridad, su fecha y hora de creación y su vencimiento.

## 4. Fuera de alcance

- Marcar tickets con el SLA vencido y escalarlos. Historia MDA-6.
- Niveles de escalamiento 1, 2 y 3. Historia MDA-5.
- Reportes de cumplimiento de SLA. Historia MDA-7.
- Horas hábiles, horarios de atención y feriados.
- Plazos para cerrar el ticket. El plazo es para responder.
- Dar de alta o de baja prioridades. La lista es fija: baja, media, alta y crítica.
- Historial de cambios de prioridad y de plazos.
- Autenticación, autorización, roles y permisos. Cualquiera puede modificar los plazos hasta que se defina la autenticación.
- Notificar al solicitante.
- Decisiones de stack. Están en [constitution.md](../../constitution.md).

## 5. Decisiones y preguntas abiertas

### Decisiones (2026-12-16)

- Las prioridades son baja, media, alta y crítica. Criterios R1, R2 y R7.
- El plazo es para responder el ticket. Criterio R3.
- Los plazos vienen configurados por defecto (crítica 4 h, alta 8 h, media 24 h, baja 72 h) y se pueden modificar en un apartado de configuración. Criterios R8 a R11.
- Las horas son corridas. Criterio R3.
- La prioridad es obligatoria al crear un ticket. Criterio R2. **Cambia MDA-1:** crear un ticket sin prioridad pasa a rechazarse.
- La prioridad se puede cambiar mientras el ticket no tenga respuesta, y el vencimiento se recalcula desde la creación. Criterios R4 y R5. Un ticket cerrado siempre tiene respuesta, así que tampoco se le cambia la prioridad.

- Al modificar un plazo, los tickets existentes conservan su vencimiento. El nuevo plazo se usa para los tickets que se crean o cambian de prioridad después. Criterio R12. Confirmado el 2026-12-16.
- La prioridad se cambia solo mientras el ticket no tiene respuesta: después de responder, el plazo ya se cumplió o venció. Criterio R5. Confirmado el 2026-12-16.

### Preguntas abiertas

- Qué pasa con los tickets creados antes de MDA-4, que no tienen prioridad ni fecha de creación. Se resuelve en el plan como decisión técnica, a revisar por el grupo.

## 6. Trazabilidad

- Historia: [MDA-4 SLA por prioridad](../../README.md#mda-4-sla-por-prioridad).
- Identificador: MDA-4. El README no contiene una URL de Jira.
- Fase: [MDA-4 — SLA por prioridad](../backlog.md). La casilla sigue en `[ ]`.
- Depende de: [MDA-1](../001-tickets/spec.md), [MDA-2](../002-asignar-responder/spec.md) y [MDA-3](../003-cerrar-tickets/spec.md).
- Stakeholders: Martín, soporte y producto; Sofía, operaciones; según [README.md](../../README.md).
- Prioridad al crear: criterios R1 a R3.
- Cambiar la prioridad: criterios R4 a R7.
- Configuración de plazos: criterios R8 a R12.
- Consultar prioridad y vencimiento: criterio R13.
- Tests: cada `R<n>` tiene al menos un test. Detalle en [pr.md](pr.md#trazabilidad).
  - R1 a R3 y R13: [tests/test_mda4_prioridad.py](../../tests/test_mda4_prioridad.py).
  - R4 a R7: [tests/test_mda4_cambiar_prioridad.py](../../tests/test_mda4_cambiar_prioridad.py).
  - R8 y R9: [tests/test_mda4_t1_base.py](../../tests/test_mda4_t1_base.py).
  - R10 a R12: [tests/test_mda4_plazos.py](../../tests/test_mda4_plazos.py).
