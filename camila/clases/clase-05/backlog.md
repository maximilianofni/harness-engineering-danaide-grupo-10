# Backlog — Mesa de Ayuda (propuesta de replanning para llegar a MDA-6)

> Es mi propuesta, para que la revise el grupo. **El backlog del grupo es [specs/backlog.md](../../../specs/backlog.md) y no cambió.** Este archivo muestra cómo quedaría si el grupo aprueba la [propuesta de replanning](replanning-propuesta.md).

Reglas de esta versión:

- **Una casilla por fase.** Marcarla quiere decir "fase cerrada": el comportamiento está hecho, cada criterio `R<n>` tiene su test y el cambio entró por Merge Request con revisión humana, como pide la [constitución](../../../constitution.md).
- **No se renumera ninguna historia.** El orden cambia, los números no.
- **No se tacha nada que no tenga merge.** Hoy ninguna fase tiene merge, así que no hay ninguna tachada.
- La trazabilidad apunta al ancla de la historia en el [README](../../../README.md), igual que en el backlog del grupo.

## Camino a MDA-6

- [ ] **MDA-1 — Crear y consultar tickets.** [Historia](../../../README.md#mda-1-crear-y-consultar-tickets) · [spec](../../../specs/001-tickets/spec.md)
  Estado: tiene código en `main` y un test por criterio (R1 a R5), pero entró con commits directos, sin PR ni revisión. **Falta para cerrarla:** que otra persona del grupo la revise con un PR.

- [ ] **MDA-11 — Conservar tickets entre reinicios.** Historia nueva, partida de MDA-1.
  Por qué: los vencimientos son de horas o días, y hoy los tickets se guardan en memoria y se pierden al reiniciar. La constitución confirma PostgreSQL. **A decidir por el grupo:** historia propia, o un criterio dentro de MDA-4.

- [ ] **MDA-4 — SLA por prioridad.** [Historia](../../../README.md#mda-4-sla-por-prioridad)
  Alcance: cargar la prioridad al crear el ticket (el spec de MDA-1 la dejó para esta historia) y calcular los vencimientos de 1ª respuesta y de resolución.

- [ ] **MDA-5 — Escalar de nivel (1, 2 y 3).** [Historia](../../../README.md#mda-5-escalar-de-nivel-1-2-y-3)
  Alcance: el ticket tiene nivel y se puede escalar. Sin MDA-2 todavía no hay personas asignadas, así que escalar cambia el nivel. El spec tiene que preguntar quién puede escalar, porque la constitución no define roles.

- [ ] **MDA-6 — SLA vencido: marcar y escalar.** [Historia](../../../README.md#mda-6-sla-vencido-marcar-y-escalar) · **meta de este replanning**
  Depende de MDA-1, MDA-4 y MDA-5. Mientras no estén MDA-2 y MDA-3, un ticket abierto vence aunque se haya atendido por fuera del sistema.
  Nota de UX: yo propongo "marcar y avisar al admin" en lugar de escalar solo ([mi propuesta](../../historias/mda-6-sla-vencido/spec.md)). Lo deciden el grupo y Martín.

## Diferidas

- [ ] **MDA-2 — Asignar y responder.** [Historia](../../../README.md#mda-2-asignar-y-responder)
  Se difiere porque MDA-6 marca y escala por fecha, sin necesidad de asignar ni responder. Cuando entre, responder tiene que cumplir el plazo de 1ª respuesta.

- [ ] **MDA-3 — Cerrar tickets.** [Historia](../../../README.md#mda-3-cerrar-tickets)
  Se difiere porque MDA-6 funciona con todos los tickets abiertos. Cuando entre, cerrar tiene que cumplir el plazo de resolución.

- [ ] **MDA-7 — Reportes para operaciones.** [Historia](../../../README.md#mda-7-reportes-para-operaciones)
  Se difiere porque MDA-6 no la necesita, y para medir el cumplimiento de SLA hacen falta respuestas y cierres (MDA-2 y MDA-3).

## Qué cambia respecto del backlog del grupo

| Antes (`specs/backlog.md`) | Después (esta propuesta) |
|---|---|
| 4 casillas por fase (objetivo, alcance, resultado, criterio) | 1 casilla por fase, con el criterio de cierre arriba, una sola vez |
| Orden 1 → 7 | MDA-1 → MDA-11 → MDA-4 → MDA-5 → MDA-6; después MDA-2, MDA-3 y MDA-7 |
| Sin historias nuevas | MDA-11, partida de MDA-1 |
| Sin estado de cada fase | Cada fase dice qué le falta o por qué se difiere |
