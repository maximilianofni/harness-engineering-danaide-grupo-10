# MDA-6 — SLA vencido: marcar y avisar (borrador)

Borrador de Cami para revisar con el grupo. Pasa a `specs/` cuando el equipo lo apruebe y las fases anteriores estén cerradas.

Este spec sigue mi [propuesta de constitución](../../proyecto/constitucion-propuesta.md). Describe el comportamiento. No elige stack, códigos de respuesta ni formato de error.

Historia: [MDA-6 SLA vencido: marcar y escalar](../../../README.md#mda-6-sla-vencido-marcar-y-escalar). Depende de [MDA-4](../mda-4-sla/spec.md) (vencimientos) y [MDA-5](../mda-5-escalar/spec.md) (niveles).

## 1. Contexto

MDA-4 calcula cuándo vence cada SLA. Esta historia se ocupa de qué pasa cuando un vencimiento llega sin que haya ocurrido su evento: sin primera respuesta, o sin finalizar.

El sistema hace dos cosas:

- **Marca** el ticket como vencido, indicando qué SLA venció. La marca queda en el ticket aunque después se responda o se finalice, porque es un hecho que pasó.
- **Avisa** a los admins, dentro del sistema.

**El ticket no sube de nivel solo.** Vencer no escala: el admin, o la persona asignada, deciden si escalar (MDA-5). Pasa lo mismo en el nivel 3, donde no hay un nivel más arriba.

> **Diferencia con la historia.** El título de la historia dice "marcar el ticket y escalarlo". Esta propuesta marca y avisa, y deja el escalado en manos de una persona. Hay que confirmarlo con el grupo (ver preguntas abiertas).

Audiencia: el admin recibe los avisos y decide; soporte ve qué tickets suyos vencieron; operaciones los cuenta (MDA-7).

## 2. Historias de usuario

Como admin,
quiero enterarme cuando un ticket vence su SLA,
para decidir si lo escalo o lo reasigno.

Como soporte,
quiero ver qué tickets míos están vencidos,
para atenderlos primero.

Como operaciones,
quiero que la marca de vencido quede registrada,
para contar los incumplimientos.

## 3. Criterios de aceptación

### Marcar

- R1. Cuando pasa el vencimiento de primera respuesta de un ticket sin que haya tenido primera respuesta, el sistema deberá marcar el ticket como vencido en primera respuesta.
- R2. Cuando pasa el vencimiento de resolución de un ticket sin que esté `finalizado`, el sistema deberá marcar el ticket como vencido en resolución.
- R3. El sistema deberá marcar un ticket como vencido a más tardar un minuto después de su vencimiento.
- R4. Cuando el sistema marca un ticket como vencido, el sistema deberá agregar al historial qué SLA venció y la fecha y hora.
- R5. Cuando el sistema marca un ticket como vencido, el sistema deberá dejar sin cambios su nivel, su estado y su persona asignada.
- R6. Cuando un ticket marcado como vencido se responde, se finaliza o se reabre, el sistema deberá conservar la marca.

### Avisar

- R7. Cuando el sistema marca un ticket como vencido, el sistema deberá crear un aviso para los usuarios admin con el ticket, el SLA vencido, el nivel y la persona asignada.
- R8. Cuando un usuario admin consulta sus avisos, el sistema deberá devolverlos del más reciente al más antiguo.
- R9. Si quien consulta los avisos no es un usuario admin, entonces el sistema deberá rechazar la consulta.

### Consultar

- R10. Cuando se lista con el filtro de vencidos, el sistema deberá devolver solo los tickets marcados que no están `finalizado`, del vencido hace más tiempo al más reciente.
- R11. Cuando se obtiene un ticket, el sistema deberá devolver también sus marcas de vencido, con el SLA y la fecha y hora de cada una.

## 4. Fuera de alcance

- Escalar automáticamente un ticket vencido (ver la diferencia con la historia, en el contexto).
- Avisar por mail: historia Avisos por mail.
- Avisos "por vencer", antes del vencimiento: es una propuesta de interfaz en las notas de MDA-4.
- Marcar como leídos o borrar avisos.
- Decisiones de stack: están en la constitución.

## 5. Preguntas abiertas

Respondidas por Cami (2026-12-11):

- Al vencer: se marca y se avisa al admin; no sube de nivel solo, solo sube si una persona lo escala (R5, R7).
- En nivel 3: lo mismo, queda marcado y se avisa al admin (R7).

Propuestas mías, para confirmar con el grupo:

- La marca de vencido se conserva aunque después se responda o se finalice (R6), para que los reportes la cuenten.
- El aviso es dentro del sistema; el mail queda para la historia Avisos por mail.

Siguen abiertas:

1. **La historia dice "marcar y escalar"**, y esta propuesta no escala sola. ¿Lo acepta el grupo como cambio de la historia? Si no, R5 cambia: el ticket sube un nivel al vencer, salvo en el nivel 3.

## 6. Trazabilidad

- Historia: [MDA-6 SLA vencido: marcar y escalar](../../../README.md#mda-6-sla-vencido-marcar-y-escalar). El README no contiene una URL de Jira.
- Fase: MDA-6 de mi [propuesta de backlog](../../proyecto/backlog-propuesta.md). La casilla sigue en `[ ]`.
- Marcar: R1 a R6. Avisar: R7 a R9. Consultar: R10 y R11.
- Tests: no hay. Para R1 a R3 los tests necesitan poder fijar la hora actual; eso se decide en el plan.
