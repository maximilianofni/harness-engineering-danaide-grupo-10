# MDA-7 — Reportes para operaciones

Este spec sigue [constitution.md](../../constitution.md). Describe el comportamiento. No elige stack.

## 1. Contexto

MDA-1 a MDA-6 permiten operar tickets de punta a punta: crear, asignar, responder, cerrar con motivo, medir el SLA y escalar, a mano o automáticamente. Operaciones necesita ver el resultado de esa operación en números. Esta historia agrega cinco reportes de solo lectura, calculados en el momento de pedirlos con los datos que el sistema ya guarda. Depende de MDA-1 a MDA-6.

Los reportes son:
- resumen;
- cumplimiento del SLA;
- motivos de cierre;
- escalamientos;
- carga por responsable.

Solo operaciones puede verlos. Cada reporte se puede pedir para un período, por fecha de creación de los tickets.

## 2. Historias de usuario

Como operaciones,
quiero ver cuántos tickets hay, cuántos abiertos y cuántos cerrados,
para conocer el volumen de trabajo.

Como operaciones,
quiero ver por prioridad cuántos tickets se respondieron a tiempo, cuántos tarde y cuánto se tarda en responder,
para saber si se cumple el SLA.

Como operaciones,
quiero ver cuántos tickets se cerraron con cada motivo,
para detectar los motivos más frecuentes.

Como operaciones,
quiero ver cuántos tickets hay en cada nivel y cuántos escalamientos fueron manuales o automáticos,
para saber cuánto se escala y por qué vía.

Como operaciones,
quiero ver cuántos tickets abiertos y vencidos tiene cada responsable,
para repartir mejor la carga.

Origen: [MDA-7 Reportes para operaciones](../../README.md#mda-7-reportes-para-operaciones). Actor: operaciones (Sofía), según [README.md](../../README.md).

## 3. Criterios de aceptación

### Acceso y período

- R1. Cuando operaciones solicita un reporte, el sistema deberá devolverlo calculado con los datos del momento.
- R2. Si un usuario de soporte solicita un reporte, entonces el sistema deberá rechazar la solicitud.
- R3. Cuando se solicita un reporte con una fecha desde, una fecha hasta o ambas, el sistema deberá considerar solo los tickets creados en ese período.
- R4. Cuando se solicita un reporte sin fechas, el sistema deberá considerar todos los tickets.
- R5. Si se solicita un reporte con una fecha inválida o con la fecha desde posterior a la fecha hasta, entonces el sistema deberá rechazar la solicitud.

### Resumen

- R6. Cuando se solicita el resumen, el sistema deberá devolver el total de tickets, la cantidad de abiertos y la cantidad de cerrados.

### Cumplimiento del SLA

- R7. Cuando se solicita el cumplimiento del SLA, el sistema deberá devolver, para cada prioridad y para el total, la cantidad de tickets respondidos a tiempo, la de respondidos tarde, la de vencidos sin respuesta y el porcentaje de cumplimiento.
- R8. Cuando se solicita el cumplimiento del SLA, el sistema deberá devolver, para cada prioridad y para el total, el tiempo promedio de respuesta en horas, desde la creación hasta la respuesta.
- R9. Mientras un ticket no tenga prioridad ni vencimiento, el sistema deberá dejarlo fuera del cumplimiento del SLA.

### Motivos de cierre

- R10. Cuando se solicita el reporte de motivos de cierre, el sistema deberá devolver la cantidad de tickets cerrados con cada motivo.

### Escalamientos

- R11. Cuando se solicita el reporte de escalamientos, el sistema deberá devolver la cantidad de tickets en cada nivel.
- R12. Cuando se solicita el reporte de escalamientos, el sistema deberá devolver la cantidad de escalamientos manuales y la de automáticos.

### Carga por responsable

- R13. Cuando se solicita la carga por responsable, el sistema deberá devolver, para cada responsable, la cantidad de tickets abiertos que tiene asignados y cuántos de ellos están vencidos.

## 4. Fuera de alcance

- Gráficos.
- Exportar a Excel, CSV u otros archivos.
- Enviar reportes por mail o programarlos.
- Guardar copias de reportes anteriores.
- Auditoría de quién hizo cada operación. Queda para otra historia.
- Reportes para soporte.
- Decisiones de stack. Están en [constitution.md](../../constitution.md).

## 5. Decisiones y preguntas abiertas

### Decisiones (2026-12-17)

- Cinco reportes: resumen, cumplimiento del SLA, motivos de cierre, escalamientos y carga por responsable. Criterios R6 a R13.
- El cumplimiento del SLA suma el tiempo promedio de respuesta. Criterio R8.
- Cada reporte acepta un período por fecha de creación; sin fechas, todos los tickets. Criterios R3 a R5.
- Solo operaciones ve los reportes. Criterios R1 y R2, con los permisos de [MDA-4b](../004b-usuarios-roles-permisos/spec.md).
- Los reportes se devuelven como datos de la API. Criterio R1.
- Se calculan al pedirlos y no se guardan. Criterio R1.
- Los tickets anteriores a MDA-4 cuentan en el resumen pero no en el cumplimiento del SLA. Criterio R9.

### Preguntas abiertas

No quedan preguntas abiertas de negocio. Quedan para el plan, a revisar por el grupo:

1. **Fórmula del porcentaje de cumplimiento.** Qué tickets entran en la cuenta: por ejemplo, si un ticket sin respuesta que todavía no venció cuenta o no.
2. **Tickets sin fecha de creación con un período pedido.** Los anteriores a MDA-4 no tienen fecha de creación.
3. **Motivos y responsables sin tickets.** Si aparecen con 0 o no aparecen.
4. **Tickets abiertos sin responsable** en la carga por responsable.
5. **Qué niveles cuentan** en el reporte de escalamientos: todos los tickets o solo los abiertos.

## 6. Trazabilidad

- Historia: [MDA-7 Reportes para operaciones](../../README.md#mda-7-reportes-para-operaciones).
- Identificador: MDA-7. El README no contiene una URL de Jira.
- Fase: [MDA-7 — Reportes para operaciones](../backlog.md). La casilla sigue en `[ ]`.
- Depende de: [MDA-1](../001-tickets/spec.md) a [MDA-6](../006-sla-vencido/spec.md), y [MDA-4b](../004b-usuarios-roles-permisos/spec.md) para los permisos.
- Stakeholder: Sofía, operaciones, según [README.md](../../README.md).
- Acceso y período: criterios R1 a R5.
- Resumen: criterio R6.
- Cumplimiento del SLA: criterios R7 a R9.
- Motivos de cierre: criterio R10.
- Escalamientos: criterios R11 y R12.
- Carga por responsable: criterio R13.
- Tests: cada `R<n>` tiene al menos un test. Detalle en [pr.md](pr.md#trazabilidad).
  - R1, R2, R4 y R6: [tests/test_mda7_resumen.py](../../tests/test_mda7_resumen.py).
  - R3 y R5: [tests/test_mda7_periodo.py](../../tests/test_mda7_periodo.py).
  - R7 a R9: [tests/test_mda7_sla.py](../../tests/test_mda7_sla.py).
  - R10: [tests/test_mda7_motivos.py](../../tests/test_mda7_motivos.py).
  - R11 y R12: [tests/test_mda7_escalamientos.py](../../tests/test_mda7_escalamientos.py).
  - R13: [tests/test_mda7_carga.py](../../tests/test_mda7_carga.py).
