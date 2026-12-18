# MDA-10 — Plazos en horario hábil (borrador)

Historia nueva propuesta por Cami: no está en el backlog del curso. Pasa a `specs/` cuando el equipo la apruebe.

Este spec sigue mi [propuesta de constitución](../../proyecto/constitucion-propuesta.md). Describe el comportamiento. No elige stack, códigos de respuesta ni formato de error.

Depende de MDA-4 ([borrador](../mda-4-sla/spec.md)). Reemplaza su criterio R3 (tiempo corrido).

## 1. Contexto

Con MDA-4, los plazos corren las 24 horas, todos los días. Si el equipo no trabaja de noche ni los fines de semana, eso promete algo que no se puede cumplir: un ticket de prioridad baja creado un viernes a la noche vence el sábado, cuando nadie está.

Esta historia hace que los plazos corran **solo en horario hábil**: de lunes a viernes de 9 a 18 al inicio, sin feriados, todo por configuración. Fuera de ese horario, el reloj se detiene y vuelve a correr al inicio del siguiente período hábil.

La prioridad urgente es la excepción posible: si el equipo tiene guardia, sus plazos siguen en tiempo corrido. Eso lo decide la configuración y hay que confirmarlo con Martín.

El sistema devuelve los vencimientos como fecha y hora reales ("vence el lunes a las 11:00"), ya calculados con el horario hábil, para que nadie tenga que hacer la cuenta.

Audiencia: todo el equipo ve los vencimientos; el admin carga el horario y los feriados en la configuración.

## 2. Historias de usuario

Como persona de soporte,
quiero que los plazos cuenten solo cuando el equipo trabaja,
para que un fin de semana no me haga vencer un ticket.

Como operaciones,
quiero que el cumplimiento se mida sobre el horario que se le promete al cliente,
para que los reportes digan la verdad.

## 3. Criterios de aceptación

- R1. El sistema deberá contar los plazos de primera respuesta y de resolución solo dentro del horario hábil de la configuración.
- R2. Cuando un ticket se crea fuera del horario hábil, el sistema deberá empezar a contar sus plazos al inicio del siguiente período hábil.
- R3. Cuando termina el horario hábil y un plazo no venció, el sistema deberá seguir contándolo desde el inicio del siguiente período hábil.
- R4. El sistema deberá excluir de los plazos los días de la lista de feriados de la configuración.
- R5. Donde la configuración indique que la prioridad urgente tiene guardia, el sistema deberá contar los plazos de los tickets urgentes en tiempo corrido.
- R6. Cuando se obtiene un ticket, el sistema deberá devolver cada vencimiento como fecha y hora reales, ya calculadas con el horario hábil.
- R7. Mientras sea fuera del horario hábil, el sistema deberá informar, para cada ticket sin finalizar, que su plazo está detenido y cuándo vuelve a correr.
- R8. Si a la configuración le falta el horario hábil, o el horario de un día termina antes de empezar, entonces el sistema deberá negarse a iniciar e indicar qué falta o es inválido.

## 4. Fuera de alcance

- Horarios distintos por cliente o por nivel.
- Zonas horarias distintas: todo el equipo trabaja en la misma.
- Pantalla para que el admin edite el horario y los feriados: por ahora, configuración.

## 5. Preguntas abiertas

Respondidas por Cami (2026-12-18):

- Los plazos corren en horario hábil (R1).
- Horario inicial: lunes a viernes de 9 a 18, sin feriados (contexto).

Para confirmar con Martín:

- ¿La prioridad urgente tiene guardia y corre las 24 horas (R5), o también va en horario hábil?

Siguen abiertas para el grupo:

- Si cambia la configuración del horario o de los feriados, ¿se recalculan los vencimientos de los tickets abiertos o se mantienen los que ya tenían?

## 6. Trazabilidad

- Historia nueva, sin ancla en el README del curso.
- Fase: "MDA-10 Horario hábil" de mi [propuesta de backlog](../../proyecto/backlog-propuesta.md). La casilla sigue en `[ ]`.
- Reemplaza MDA-4 R3.
- Tests: no hay. Los tests necesitan poder fijar la hora actual y la configuración; eso se decide en el plan.
