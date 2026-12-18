# MDA-8 — Línea de tiempo de atención y notas internas (borrador)

Historia nueva propuesta por Cami: no está en el backlog del curso. Pasa a `specs/` cuando el equipo la apruebe.

Este spec sigue mi [propuesta de constitución](../../proyecto/constitucion-propuesta.md). Describe el comportamiento. No elige stack, códigos de respuesta ni formato de error.

Depende de MDA-2 ([borrador](../mda-2-asignar-responder/spec.md)), MDA-4 ([borrador](../mda-4-sla/spec.md)) y MDA-5 ([borrador](../mda-5-escalar/spec.md)).

## 1. Contexto

Hasta ahora, todo lo que se escribe en un ticket es una respuesta al cliente (MDA-2). Cuando un ticket se complica, el equipo necesita dejar registro de lo que va pasando sin que eso le llegue al cliente: qué se probó, qué falta, a quién se consultó.

Esta historia suma dos cosas:

- **Notas internas.** Las escribe cualquiera del equipo, tenga o no el ticket asignado. Solo las ve el equipo. No cuentan como respuesta al cliente ni cambian el SLA.
- **Línea de tiempo de atención.** Todo lo que le pasó al ticket, en orden, y cuánto tiempo estuvo en cada etapa: sin asignar, con cada persona y esperando al cliente. Así se ve dónde se fue el tiempo sin culpar a quien lo tenía al final.

El sistema ya guarda casi todos los eventos en el historial (MDA-2 R4, MDA-3 R8, MDA-5 R4, MDA-6 R4). Esta historia los ordena en una sola línea y calcula el tiempo de cada etapa.

Audiencia: soporte y admin escriben notas y leen la línea de tiempo; operaciones la lee y ve los tiempos por etapa en los reportes.

## 2. Historias de usuario

Como persona de soporte,
quiero dejar una nota interna en un ticket,
para que el equipo sepa qué probé sin que le llegue al cliente.

Como persona que toma un ticket escalado,
quiero ver todo lo que pasó, en orden,
para no empezar de cero.

Como operaciones,
quiero saber cuánto tiempo pasan los tickets en cada etapa,
para saber dónde se demora la atención.

## 3. Criterios de aceptación

### Notas internas

- R1. Cuando un usuario admin o soporte agrega una nota interna con un texto no vacío después de recortar espacios, el sistema deberá guardarla con su autor y su fecha y hora.
- R2. Si quien agrega la nota es un usuario operaciones, entonces el sistema deberá rechazar la nota sin guardarla.
- R3. Si el texto de la nota queda vacío después de recortar espacios, entonces el sistema deberá rechazar la nota sin guardarla.
- R4. Cuando se guarda una nota interna, el sistema deberá dejar sin cambios el estado del ticket, su persona asignada, su nivel y sus SLA.
- R5. Mientras un ticket esté `finalizado`, el sistema deberá aceptar notas internas.

### Línea de tiempo

- R6. Cuando se obtiene un ticket, el sistema deberá devolver su línea de tiempo en orden cronológico, con la creación, las asignaciones, las tomas, las respuestas al cliente, las notas internas, las esperas, los cambios de nivel, los vencimientos, la finalización y las reaperturas.
- R7. Cuando se devuelve la línea de tiempo, el sistema deberá identificar cada nota interna como interna, distinta de las respuestas al cliente.
- R8. Cuando se obtiene un ticket, el sistema deberá devolver cuánto tiempo estuvo en cada etapa: sin asignar en cada nivel, asignado a cada persona y esperando al cliente.
- R9. Cuando se calcula el tiempo de cada etapa, el sistema deberá contar el tiempo de la misma forma que el SLA del ticket (MDA-10).

### Reporte

- R10. Cuando un usuario operaciones o admin pide el reporte de tiempos por etapa para un período, el sistema deberá devolver, para cada nivel, el tiempo promedio sin asignar y el tiempo promedio con una persona asignada.

### Errores

- R11. Si se intenta agregar una nota a un ticket que no existe, entonces el sistema deberá indicar que el ticket no existe.

## 4. Fuera de alcance

- Mencionar a una persona en una nota (@) y avisarle: historia Avisos por mail.
- Editar o borrar notas: quedan como registro.
- Adjuntar archivos.
- Notas visibles para el cliente: para eso están las respuestas (MDA-2).

## 5. Preguntas abiertas

Respondidas por Cami (2026-12-18):

- Quién escribe notas: admin y soporte, tengan o no el ticket asignado (R1). Operaciones no (R2).
- Las notas no cuentan como respuesta ni cambian el SLA (R4).

Propuestas mías, para confirmar con el grupo:

- Se pueden dejar notas en tickets finalizados (R5), por ejemplo para contar qué se aprendió.
- El reporte de tiempos por etapa (R10) extiende los reportes de MDA-7.

Siguen abiertas: ninguna.

## 6. Trazabilidad

- Historia nueva, sin ancla en el README del curso.
- Fase: "MDA-8 Línea de tiempo y notas internas" de mi [propuesta de backlog](../../proyecto/backlog-propuesta.md). La casilla sigue en `[ ]`.
- Notas internas: R1 a R5. Línea de tiempo: R6 a R9. Reporte: R10. Errores: R11.
- Tests: no hay. Este spec todavía no tiene plan ni tareas.
