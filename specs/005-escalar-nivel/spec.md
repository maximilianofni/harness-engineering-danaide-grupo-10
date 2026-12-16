# MDA-5 — Escalar de nivel (1, 2 y 3)

Este spec sigue [constitution.md](../../constitution.md). Describe el comportamiento. No elige stack.

## 1. Contexto

MDA-1 a MDA-4b permiten operar tickets con prioridad y vencimiento, con usuarios y permisos. Los stakeholders piden escalamiento en tres niveles: un ticket que el nivel actual no puede resolver pasa a un nivel más especializado. Esta historia es el escalamiento manual. El escalamiento automático cuando vence el SLA es MDA-6, que usará lo construido acá. Depende de MDA-1 a MDA-4b.

Todo ticket empieza en nivel 1. Se puede subir o bajar de a un nivel, mientras el ticket no tenga respuesta, indicando un motivo. Cada cambio de nivel queda en un historial con el nivel anterior, el nivel nuevo, el motivo, la fecha y hora y el usuario que lo hizo. Escalar no cambia el responsable ni el vencimiento.

## 2. Historias de usuario

Como soporte,
quiero subir un ticket al nivel siguiente indicando por qué,
para que lo atienda un nivel más especializado.

Como soporte,
quiero bajar un ticket al nivel anterior indicando por qué,
para corregir un escalamiento que no hacía falta.

Como soporte u operaciones,
quiero ver el nivel actual de un ticket y su historial de escalamientos,
para saber por qué niveles pasó, cuándo, por qué y quién lo escaló.

Origen: [MDA-5 Escalar de nivel (1, 2 y 3)](../../README.md#mda-5-escalar-de-nivel-1-2-y-3). Actores: soporte (Martín) y operaciones (Sofía), según [README.md](../../README.md).

## 3. Criterios de aceptación

### Nivel inicial

- R1. Cuando se crea un ticket, el sistema deberá asignarle el nivel 1.

### Cambiar de nivel

- R2. Cuando se solicita cambiar un ticket sin respuesta al nivel inmediato superior o inferior a su nivel actual, con un motivo, el sistema deberá registrar el nuevo nivel como nivel actual del ticket.
- R3. Cuando el sistema cambia el nivel de un ticket, el sistema deberá guardar en el historial de escalamientos del ticket el nivel anterior, el nivel nuevo, el motivo, la fecha y hora del cambio y el usuario que lo solicitó.
- R4. Si se solicita cambiar un ticket a un nivel que no es el inmediato superior ni el inmediato inferior a su nivel actual, o a un nivel que no es 1, 2 ni 3, entonces el sistema deberá rechazar el cambio sin modificar el ticket.
- R5. Si se solicita cambiar el nivel de un ticket que ya tiene respuesta, entonces el sistema deberá rechazar el cambio sin modificar el ticket.
- R6. Si se solicita cambiar el nivel de un ticket que no existe, entonces el sistema deberá rechazar el cambio.
- R7. Si se solicita cambiar el nivel de un ticket sin motivo, entonces el sistema deberá rechazar el cambio sin modificar el ticket.

### Efectos

- R8. Cuando el sistema cambia el nivel de un ticket, el sistema deberá mantener su responsable, su prioridad y su vencimiento.

### Consultar

- R9. Cuando se obtiene un ticket, el sistema deberá devolver su nivel actual y su historial de escalamientos.

## 4. Fuera de alcance

- Escalar automáticamente cuando vence el SLA. Historia MDA-6.
- Responsables por nivel, o cambiar el responsable al escalar.
- Cambiar el vencimiento al escalar.
- Saltar niveles (de 1 a 3 o de 3 a 1).
- Una lista fija de motivos de escalamiento. En MDA-5 el motivo es texto libre.
- Permisos distintos por nivel. Soporte y operaciones escalan por igual.
- Notificar al solicitante o al nuevo nivel.
- Reportes de escalamientos. Historia MDA-7.
- Decisiones de stack. Están en [constitution.md](../../constitution.md).

## 5. Decisiones y preguntas abiertas

### Decisiones (2026-12-16)

- Todo ticket empieza en nivel 1. Criterio R1.
- Se sube y se baja de a un nivel; no se saltan niveles. Criterios R2 y R4.
- Escalan soporte y operaciones. Criterio R2, con los permisos de [MDA-4b](../004b-usuarios-roles-permisos/spec.md).
- Se escala solo mientras el ticket no tenga respuesta, igual que reasignar y cambiar la prioridad. Criterio R5. Un ticket cerrado siempre tiene respuesta, así que tampoco se escala.
- Escalar no cambia el responsable. Criterio R8.
- El motivo es un comentario libre obligatorio. Criterios R2 y R7.
- Cada escalamiento queda en un historial con nivel anterior, nivel nuevo, motivo, fecha y hora y usuario. Criterio R3.
- Escalar no cambia el vencimiento del SLA. Criterio R8.

### Preguntas abiertas

No quedan preguntas abiertas de negocio. Los tickets creados antes de MDA-5 quedan en nivel 1: lo resuelve el plan (D1), a revisar por el grupo.

## 6. Trazabilidad

- Historia: [MDA-5 Escalar de nivel (1, 2 y 3)](../../README.md#mda-5-escalar-de-nivel-1-2-y-3).
- Identificador: MDA-5. El README no contiene una URL de Jira.
- Fase: [MDA-5 — Escalar de nivel](../backlog.md). La casilla sigue en `[ ]`.
- Depende de: [MDA-1](../001-tickets/spec.md) a [MDA-4](../004-sla-por-prioridad/spec.md) y [MDA-4b](../004b-usuarios-roles-permisos/spec.md).
- Lo usa: MDA-6, que escalará automáticamente.
- Stakeholders: Martín, soporte y producto; Sofía, operaciones; según [README.md](../../README.md).
- Nivel inicial: criterio R1.
- Cambiar de nivel: criterios R2 a R7.
- Efectos: criterio R8.
- Consultar: criterio R9.
- Tests: cada `R<n>` tiene al menos un test. Detalle en [pr.md](pr.md#trazabilidad).
  - R1 y R9: [tests/test_mda5_t1_base.py](../../tests/test_mda5_t1_base.py).
  - R2, R3 y R9: [tests/test_mda5_escalar.py](../../tests/test_mda5_escalar.py).
  - R4, R6 y R7: [tests/test_mda5_rechazos.py](../../tests/test_mda5_rechazos.py).
  - R5 y R2 (carrera): [tests/test_mda5_despues_de_responder.py](../../tests/test_mda5_despues_de_responder.py).
  - R8 y R2 (permisos): [tests/test_mda5_efectos.py](../../tests/test_mda5_efectos.py).
