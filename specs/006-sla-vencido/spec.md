# MDA-6 — SLA vencido: marcar y escalar

Este spec sigue [constitution.md](../../constitution.md). Describe el comportamiento. No elige stack.

## 1. Contexto

Desde MDA-4 cada ticket tiene un vencimiento: el plazo para responderlo según su prioridad. Desde MDA-5 un ticket se puede escalar de nivel 1 a 2 y de 2 a 3. Esta historia une las dos. Cuando un ticket llega a su vencimiento sin respuesta, el sistema lo marca como vencido y lo sube un nivel automáticamente, sin que nadie tenga que hacerlo. Depende de MDA-1 a MDA-5.

Un ticket vencido se marca y conserva la marca aunque después se responda o se cierre. El sistema revisa los tickets cada cierta cantidad de minutos y escala una sola vez a cada ticket vencido. El escalamiento automático queda en el mismo historial que los manuales, con el motivo "SLA vencido" y sin usuario. Escalar no cambia la prioridad, el responsable ni el vencimiento. Para que los vencidos no se pierdan de vista, aparecen primero en el listado de tickets.

## 2. Historias de usuario

Como operaciones,
quiero que un ticket sin respuesta se marque como vencido al pasar su plazo,
para saber qué tickets no cumplieron el SLA.

Como operaciones,
quiero que un ticket vencido suba de nivel automáticamente,
para que lo atienda un nivel más especializado sin esperar a que alguien lo note.

Como soporte,
quiero ver primero los tickets vencidos, del más atrasado al menos atrasado,
para atender primero lo más urgente.

Origen: [MDA-6 SLA vencido: marcar y escalar](../../README.md#mda-6-sla-vencido-marcar-y-escalar). Actores: soporte (Martín) y operaciones (Sofía), según [README.md](../../README.md).

## 3. Criterios de aceptación

### Marcar

- R1. Mientras un ticket no tiene respuesta y su vencimiento ya pasó, el sistema deberá marcarlo como vencido.
- R2. Cuando se responde un ticket después de su vencimiento, el sistema deberá mantener su marca de vencido, también después de cerrarlo.
- R3. Cuando se responde un ticket antes de su vencimiento, el sistema deberá dejarlo sin marca de vencido.

### Escalar automáticamente

- R4. Cuando el sistema revisa los tickets y encuentra un ticket vencido sin respuesta, en nivel 1 o 2, que todavía no escaló automáticamente, el sistema deberá subirlo al nivel inmediato superior.
- R5. Cuando el sistema escala un ticket automáticamente, el sistema deberá guardar en el historial de escalamientos el nivel anterior, el nivel nuevo, el motivo "SLA vencido", la fecha y hora del cambio y ningún usuario.
- R6. Si un ticket vencido ya escaló automáticamente, entonces el sistema no deberá escalarlo automáticamente de nuevo, aunque una persona lo haya bajado de nivel después.
- R7. Si un ticket vencido sin respuesta está en nivel 3, entonces el sistema deberá mantenerlo en nivel 3 con la marca de vencido.
- R8. El sistema deberá revisar los tickets vencidos cada 5 minutos por defecto. La frecuencia se podrá configurar.
- R9. Cuando el sistema escala un ticket automáticamente, el sistema deberá mantener su responsable, su prioridad y su vencimiento.

### Consultar

- R10. Cuando se obtiene o se lista un ticket, el sistema deberá devolver si está vencido.
- R11. Cuando se listan los tickets, el sistema deberá devolver primero los vencidos sin respuesta, del vencimiento más antiguo al más reciente, y después los demás en orden de creación.
- R12. Cuando se listan los tickets pidiendo solo los vencidos, el sistema deberá devolver solo los tickets con la marca de vencido.

## 4. Fuera de alcance

- Cambiar la prioridad automáticamente al vencer. La prioridad describe qué tan grave es el problema, y cambiarla recalcularía el vencimiento (MDA-4).
- Asignar o cambiar el responsable automáticamente al vencer.
- Un nuevo plazo por nivel, para que el ticket siga subiendo hasta el nivel 3.
- Escalar automáticamente más de una vez el mismo ticket.
- Notificar por mail u otro medio cuando un ticket vence.
- Horas hábiles, horarios de atención y feriados. El vencimiento se cuenta en horas corridas, como en MDA-4.
- Reportes de vencimientos. Historia MDA-7.
- Decisiones de stack. Están en [constitution.md](../../constitution.md).

## 5. Decisiones y preguntas abiertas

### Decisiones (2026-12-16)

- Un ticket está vencido si pasó su vencimiento sin respuesta. Criterios R1 y R3.
- La marca de vencido queda aunque después se responda o se cierre, para los reportes de MDA-7. Criterio R2.
- El sistema revisa solo, cada 5 minutos por defecto, con frecuencia configurable. Criterios R4 y R8.
- Sube un solo nivel, una sola vez. Criterios R4 y R6.
- En nivel 3 se marca pero no se escala. Criterio R7.
- En el historial, motivo "SLA vencido" y sin usuario, como se dejó preparado en MDA-5. Criterio R5.
- Una persona puede bajarlo de nivel con las reglas de MDA-5, y el sistema no lo vuelve a subir. Criterio R6.
- Filtro para listar solo los vencidos, para soporte y operaciones. Criterio R12.
- Al vencer no cambian la prioridad ni el responsable. Los vencidos sin respuesta aparecen primero en el listado, del más atrasado al menos atrasado. Criterios R9 y R11.

### Confirmado por el grupo en la clase (2026-12-18)

- **¿Horas hábiles?** No. El plazo se cuenta en horas corridas, sin horario de atención ni feriados, igual que el vencimiento de MDA-4. El vencimiento ya está calculado cuando el ticket vence: MDA-6 no lo recalcula.
- **¿Y el nivel 3?** Un ticket vencido sin respuesta en nivel 3 queda marcado como vencido y no sube más, porque no hay nivel 4. No se avisa a nadie: las notificaciones siguen fuera de alcance. Criterio R7.

### Preguntas abiertas

No quedan preguntas abiertas de negocio. Quedan para el plan, a revisar por el grupo:

1. **Tickets anteriores a MDA-4.** No tienen vencimiento, así que nunca vencen.
2. **Cambio de prioridad antes de responder.** Si un ticket vencido cambia a una prioridad con plazo más largo, su vencimiento se recalcula y puede dejar de estar vencido. Si ya había escalado, no vuelve a escalar (R6).

## 6. Trazabilidad

- Historia: [MDA-6 SLA vencido: marcar y escalar](../../README.md#mda-6-sla-vencido-marcar-y-escalar).
- Identificador: MDA-6. El README no contiene una URL de Jira.
- Fase: [MDA-6 — SLA vencido: marcar y escalar](../backlog.md). La casilla sigue en `[ ]`.
- Depende de: [MDA-4](../004-sla-por-prioridad/spec.md), [MDA-5](../005-escalar-nivel/spec.md) y, para los permisos, [MDA-4b](../004b-usuarios-roles-permisos/spec.md).
- Stakeholders: Martín, soporte y producto; Sofía, operaciones; según [README.md](../../README.md).
- Marcar: criterios R1 a R3.
- Escalar automáticamente: criterios R4 a R9.
- Consultar: criterios R10 a R12.
- Tests: cada `R<n>` tiene al menos un test. Detalle en [pr.md](pr.md#trazabilidad).
  - R8 (configuración) y R10: [tests/test_mda6_t1_base.py](../../tests/test_mda6_t1_base.py).
  - R1 a R3 y R10: [tests/test_mda6_marca.py](../../tests/test_mda6_marca.py).
  - R4, R5, R7 y R9: [tests/test_mda6_escalar_vencidos.py](../../tests/test_mda6_escalar_vencidos.py).
  - Tests de R6: [tests/test_mda6_una_sola_vez.py](../../tests/test_mda6_una_sola_vez.py).
  - Tests de R8: [tests/test_mda6_revisor.py](../../tests/test_mda6_revisor.py).
  - R11 y R12: [tests/test_mda6_listado.py](../../tests/test_mda6_listado.py).
