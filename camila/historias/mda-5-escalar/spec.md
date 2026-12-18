# MDA-5 — Escalar de nivel (1, 2 y 3) (borrador)

Borrador de Cami para revisar con el grupo. Pasa a `specs/` cuando el equipo lo apruebe y las fases anteriores estén cerradas.

Este spec sigue mi [propuesta de constitución](../../proyecto/constitucion-propuesta.md). Describe el comportamiento. No elige stack, códigos de respuesta ni formato de error.

Historia: [MDA-5 Escalar de nivel (1, 2 y 3)](../../../README.md#mda-5-escalar-de-nivel-1-2-y-3). Depende de MDA-2 ([borrador](../mda-2-asignar-responder/spec.md)) y de la historia Usuarios y roles.

## 1. Contexto

Soporte trabaja en tres niveles. Cada persona de soporte tiene un nivel, 1, 2 o 3, que le asigna el admin en la historia Usuarios y roles. Cada ticket también tiene un nivel: arranca en 1.

Cuando quien tiene el ticket no lo puede resolver, lo **escala**: el ticket sube un nivel, queda sin persona asignada y vuelve a `abierto`. Después, una persona de soporte del nivel nuevo lo **toma**. Es la única excepción a la regla de MDA-2 de que nadie de soporte se asigna tickets solo.

El admin también puede **bajar** un ticket de nivel, por ejemplo si se escaló por error.

Esta historia cambia una regla de MDA-2: solo se puede asignar un ticket a una persona de su mismo nivel (R10).

Escalar no cambia los vencimientos del SLA (MDA-4).

Audiencia: soporte escala y toma; el admin escala, baja y asigna; operaciones ve cuántos hay en cada nivel (MDA-7).

## 2. Historias de usuario

Como persona asignada,
quiero escalar un ticket que no puedo resolver,
para que lo atienda alguien con más experiencia.

Como persona de soporte de nivel 2 o 3,
quiero tomar un ticket escalado a mi nivel,
para atenderlo sin esperar a que me lo asignen.

Como admin,
quiero bajar un ticket de nivel,
para corregir una escalada que no hacía falta.

## 3. Criterios de aceptación

### Nivel inicial

- R1. Cuando el sistema registra un ticket nuevo, el sistema deberá dejarlo en nivel 1.

### Escalar y bajar

- R2. Cuando la persona asignada o un usuario admin escala un ticket de nivel 1 o 2 con un motivo no vacío, el sistema deberá subirlo un nivel, dejarlo sin persona asignada y pasarlo a `abierto`.
- R3. Cuando un usuario admin baja de nivel un ticket de nivel 2 o 3 con un motivo no vacío, el sistema deberá bajarlo un nivel, dejarlo sin persona asignada y pasarlo a `abierto`.
- R4. Cuando se escala o se baja un ticket, el sistema deberá agregar al historial quién lo hizo, el nivel anterior, el nivel nuevo, el motivo y la fecha y hora.
- R5. Si se intenta escalar un ticket de nivel 3 o bajar un ticket de nivel 1, entonces el sistema deberá rechazar el cambio sin modificar el ticket.
- R6. Si quien escala no es la persona asignada ni un usuario admin, o quien baja no es un usuario admin, entonces el sistema deberá rechazar el cambio sin modificar el ticket.
- R7. Si el motivo queda vacío después de recortar espacios, entonces el sistema deberá rechazar el cambio sin modificar el ticket.

### Tomar y asignar

- R8. Cuando una persona de soporte toma un ticket `abierto` de nivel 2 o 3 que es de su mismo nivel, el sistema deberá registrarla como asignada y pasar el ticket a `asignado`.
- R9. Si quien toma el ticket no es de soporte, no tiene el nivel del ticket, o el ticket es de nivel 1, entonces el sistema deberá rechazar la toma sin modificar el ticket.
- R10. Si se asigna o se reasigna un ticket a una persona de soporte de otro nivel, entonces el sistema deberá rechazar la asignación sin modificar el ticket.

### Consultar

- R11. Cuando se obtiene un ticket, el sistema deberá devolver también su nivel y el historial de cambios de nivel.
- R12. Si se intenta escalar, bajar o tomar un ticket que no existe, entonces el sistema deberá indicar que el ticket no existe.

## 4. Fuera de alcance

- Dar o cambiar el nivel de cada persona: historia Usuarios y roles.
- Escalar solo porque venció el SLA: MDA-6 marca y avisa; escalar sigue siendo una decisión de una persona.
- Saltear niveles (de 1 a 3 directo).
- Avisar por mail a las personas del nivel nuevo: historia Avisos por mail.
- Decisiones de stack: están en la constitución.

## 5. Preguntas abiertas

Respondidas por Cami (2026-12-11):

- Niveles: cada persona de soporte tiene uno, y el ticket arranca en 1 (R1, R10).
- Al escalar: el ticket queda sin persona asignada y lo toma alguien del nivel nuevo (R2, R8).
- Quién escala: la persona asignada o el admin. Quién baja: el admin (R2, R3, R6).

Propuestas mías, para confirmar con el grupo:

- Escalar y bajar piden un motivo (R7), para que la persona que lo toma sepa qué se intentó.
- "Tomar" vale solo en los niveles 2 y 3 (R8, R9). En el nivel 1 asigna el admin, como en MDA-2, también cuando un ticket se baja a nivel 1.
- La regla de R10 se suma a MDA-2: hay que acordar con el grupo cambiar su criterio R5.

Siguen abiertas: ninguna.

## 6. Trazabilidad

- Historia: [MDA-5 Escalar de nivel (1, 2 y 3)](../../../README.md#mda-5-escalar-de-nivel-1-2-y-3). El README no contiene una URL de Jira.
- Fase: MDA-5 de mi [propuesta de backlog](../../proyecto/backlog-propuesta.md). La casilla sigue en `[ ]`.
- Nivel inicial: R1. Escalar y bajar: R2 a R7. Tomar y asignar: R8 a R10. Consultar: R11 y R12.
- Tests: no hay. Este spec todavía no tiene plan ni tareas.
