# MDA-7 — Reportes para operaciones (borrador)

Borrador de Cami para revisar con el grupo. Pasa a `specs/` cuando el equipo lo apruebe y las fases anteriores estén cerradas.

Este spec sigue mi [propuesta de constitución](../clase-02-mda-2/constitucion-propuesta.md). Describe el comportamiento. No elige stack, códigos de respuesta ni formato de error.

Historia: [MDA-7 Reportes para operaciones](../../README.md#mda-7-reportes-para-operaciones). Depende de [MDA-4](../mda-4-sla/spec.md) (cumplimiento), [MDA-5](../mda-5-escalar/spec.md) (niveles) y [MDA-6](../mda-6-sla-vencido/spec.md) (marcas de vencido).

## 1. Contexto

Operaciones necesita dos reportes:

- **Abiertos por nivel:** cuántos tickets sin finalizar hay en cada nivel y cuántos de esos están vencidos. Es una foto de ahora.
- **Cumplimiento de SLA:** de los tickets creados en un período, cuántos cumplieron y cuántos no, para la primera respuesta y para la resolución, separados por prioridad.

Un ticket "abierto" en este reporte es cualquiera que no está `finalizado`: `abierto`, `asignado` o `respondido`.

Los reportes los ven las personas con el rol nuevo **operaciones**, que es de solo lectura, y el admin. Ese rol se suma a mi [propuesta de constitución](../clase-02-mda-2/constitucion-propuesta.md).

Audiencia: operaciones (Sofía, en el encargo) y el admin.

## 2. Historias de usuario

Como operaciones,
quiero ver cuántos tickets abiertos hay en cada nivel,
para saber dónde se acumula el trabajo.

Como operaciones,
quiero ver el cumplimiento de SLA de un período,
para medir si el equipo cumple lo que promete.

Como admin,
quiero ver los mismos reportes,
para decidir cómo repartir a las personas entre niveles.

## 3. Criterios de aceptación

### Abiertos por nivel

- R1. Cuando un usuario operaciones o admin pide el reporte de abiertos por nivel, el sistema deberá devolver, para cada nivel 1, 2 y 3, la cantidad de tickets que no están `finalizado`, incluyendo los niveles con cero.
- R2. Cuando se pide el reporte de abiertos por nivel, el sistema deberá devolver también, para cada nivel, cuántos de esos tickets tienen alguna marca de vencido.

### Cumplimiento de SLA

- R3. Cuando un usuario operaciones o admin pide el reporte de cumplimiento para un período, el sistema deberá considerar los tickets creados entre la fecha de inicio y la fecha de fin, incluyendo ambas.
- R4. Cuando se pide el reporte de cumplimiento, el sistema deberá devolver, para el SLA de primera respuesta y para el de resolución, la cantidad de tickets `cumplido`, la de `incumplido` y el porcentaje de cumplimiento.
- R5. Cuando se pide el reporte de cumplimiento, el sistema deberá devolver los mismos resultados también separados por prioridad.
- R6. Cuando se calcula el porcentaje de cumplimiento, el sistema deberá dejar afuera los tickets con el SLA `en curso` e informarlos aparte.
- R7. Si no hay tickets con el SLA `cumplido` ni `incumplido` en el período, entonces el sistema deberá informar el porcentaje como sin datos, no como cero.

### Acceso y errores

- R8. Si la fecha de inicio es posterior a la fecha de fin, entonces el sistema deberá rechazar el pedido del reporte.
- R9. Si quien pide un reporte no es un usuario operaciones ni admin, entonces el sistema deberá rechazar el pedido.
- R10. Si un usuario operaciones intenta crear, asignar, responder, finalizar o escalar un ticket, entonces el sistema deberá rechazar la acción.

## 4. Fuera de alcance

- Exportar los reportes (planilla, PDF).
- Gráficos: el spec devuelve los números; cómo se dibujan va en las notas de UX.
- Reportes por persona de soporte.
- Tiempos promedio de respuesta y de resolución.
- Enviar los reportes por mail de forma periódica.
- Decisiones de stack: están en la constitución.

## 5. Preguntas abiertas

Respondidas por Cami (2026-12-11):

- Quién ve los reportes: un rol nuevo, operaciones, de solo lectura, y el admin (R9, R10).

Propuestas mías, para confirmar con el grupo:

- "Abierto" quiere decir "no finalizado" (R1).
- El período se cuenta por fecha de creación del ticket (R3).
- Los SLA en curso no bajan el porcentaje: se informan aparte (R6, R7).
- No hay reportes por persona: medir personas cambia cómo trabaja el equipo, y eso lo tiene que decidir el grupo.

Siguen abiertas: ninguna.

## 6. Trazabilidad

- Historia: [MDA-7 Reportes para operaciones](../../README.md#mda-7-reportes-para-operaciones). El README no contiene una URL de Jira.
- Fase: MDA-7 de mi [propuesta de backlog](../clase-02-mda-2/backlog-propuesta.md). La casilla sigue en `[ ]`.
- Abiertos por nivel: R1 y R2. Cumplimiento de SLA: R3 a R7. Acceso y errores: R8 a R10.
- Tests: no hay. Este spec todavía no tiene plan ni tareas.
