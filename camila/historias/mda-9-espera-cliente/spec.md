# MDA-9 — Esperando al cliente: pausar el plazo de resolución (borrador)

Historia nueva propuesta por Cami: no está en el backlog del curso. Pasa a `specs/` cuando el equipo la apruebe.

Este spec sigue mi [propuesta de constitución](../../proyecto/constitucion-propuesta.md). Describe el comportamiento. No elige stack, códigos de respuesta ni formato de error.

Depende de MDA-2 ([borrador](../mda-2-asignar-responder/spec.md)), MDA-4 ([borrador](../mda-4-sla/spec.md)) y MDA-10 ([borrador](../mda-10-horario-habil/spec.md)).

## 1. Contexto

A veces el equipo no puede avanzar porque le pidió algo al cliente (una captura, un dato, una prueba) y el cliente no contesta. Con MDA-4, el plazo de resolución sigue corriendo igual y vence por una demora que no es del equipo.

Esta historia agrega el estado **`en espera`**: la persona asignada lo usa cuando le pidió algo al cliente. Mientras el ticket está en espera, el plazo de resolución se detiene.

Tres reglas para que se use bien:

- **Solo frena el plazo de resolución.** El de primera respuesta no: para pedirle algo al cliente, primero hay que responderle. Por eso solo se puede poner en espera un ticket `respondido`.
- **El sistema no sabe cuándo contesta el cliente**, porque el cliente no usa el sistema. La persona asignada indica "el cliente respondió", y el plazo vuelve a correr.
- **La espera tiene un límite** (3 días hábiles al inicio, por configuración). Si se cumple, el plazo vuelve a correr solo. Cada espera pide un motivo y queda en el historial, para que no se use para esquivar el vencimiento.

Ciclo de vida con esta historia: abierto → asignado → respondido ⇄ en espera → finalizado.

Audiencia: la persona asignada pone en espera y reanuda; el admin puede reanudar; operaciones ve cuánto tiempo hubo en espera.

## 2. Historias de usuario

Como persona asignada,
quiero indicar que estoy esperando una respuesta del cliente,
para que esa espera no cuente en el plazo de resolución.

Como admin,
quiero ver qué tickets están en espera y desde cuándo,
para que ninguno quede olvidado.

## 3. Criterios de aceptación

### Poner en espera

- R1. Cuando la persona asignada pone en espera un ticket `respondido` con un motivo no vacío después de recortar espacios, el sistema deberá pasarlo a `en espera` y detener su plazo de resolución.
- R2. Si el ticket no está `respondido`, o quien lo pone en espera no es la persona asignada, entonces el sistema deberá rechazar la espera sin cambiar el ticket.
- R3. Si el motivo queda vacío después de recortar espacios, entonces el sistema deberá rechazar la espera sin cambiar el ticket.

### Mientras está en espera

- R4. Mientras un ticket esté `en espera`, el sistema deberá excluir ese tiempo del plazo de resolución y correr su vencimiento en la misma cantidad.
- R5. Mientras un ticket esté `en espera`, el sistema deberá dejarlo sin marcar como vencido en resolución.
- R6. Mientras un ticket esté `en espera`, el sistema deberá permitir responderlo, reasignarlo y finalizarlo sin que el plazo vuelva a correr.
- R7. Mientras un ticket esté `en espera`, el sistema deberá rechazar escalarlo.

### Volver a correr

- R8. Cuando la persona asignada indica que el cliente respondió, o un usuario admin reanuda el ticket, el sistema deberá pasarlo a `respondido` y volver a correr su plazo de resolución.
- R9. Cuando un ticket cumple en espera el límite de la configuración, el sistema deberá pasarlo a `respondido`, volver a correr su plazo y agregar al historial que la espera terminó por tiempo.
- R10. Cuando un ticket se pone en espera o vuelve a correr, el sistema deberá agregar al historial quién lo hizo, el motivo y la fecha y hora.

### Reporte y errores

- R11. Cuando se pide el reporte de cumplimiento (MDA-7), el sistema deberá devolver también cuántos tickets del período estuvieron en espera y el tiempo total en espera.
- R12. Si se intenta poner en espera o reanudar un ticket que no existe, entonces el sistema deberá indicar que el ticket no existe.

## 4. Fuera de alcance

- Que el cliente responda desde el sistema o por mail y el ticket se reanude solo: necesita un canal con el cliente.
- Pausar el plazo de primera respuesta.
- Otros motivos de pausa (por ejemplo, esperar a un proveedor): pueden sumarse después con la misma regla.

## 5. Preguntas abiertas

Respondidas por Cami (2026-12-18):

- Se pausa cuando se espera al cliente (contexto, R1).
- Solo se pausa el plazo de resolución (R1, R4).

Propuestas mías, para confirmar con el grupo:

- El límite inicial es de 3 días hábiles (R9).
- Mientras está en espera se puede finalizar, porque a veces el cliente confirma que se resolvió solo (R6).
- Mientras está en espera no se escala (R7): si hace falta otro nivel, primero se reanuda.

Para confirmar con Martín, porque cambia lo que se le promete al cliente:

- ¿Pausar el plazo es aceptable para el negocio?

## 6. Trazabilidad

- Historia nueva, sin ancla en el README del curso.
- Fase: "MDA-9 Esperando al cliente" de mi [propuesta de backlog](../../proyecto/backlog-propuesta.md). La casilla sigue en `[ ]`.
- Cambia MDA-3 R1: también se puede finalizar un ticket `en espera`.
- Poner en espera: R1 a R3. Mientras está en espera: R4 a R7. Volver a correr: R8 a R10. Reporte y errores: R11 y R12.
- Tests: no hay. Para R9 los tests necesitan poder fijar la hora actual; eso se decide en el plan.
