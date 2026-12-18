# Backlog — Mesa de Ayuda (propuesta de Cami)

> **Propuesta de Cami (2026-12-11).** Es una versión de [specs/backlog.md](../../specs/backlog.md) del grupo con los cambios del [replanning](../clases/clase-02/replanning.md). El backlog del grupo no cambia hasta que el equipo lo apruebe.
>
> Cambios respecto del backlog del grupo:
>
> 1. **Una sola casilla por fase.** Hoy cada fase tiene cuatro casillas (objetivo, alcance, resultado y criterio de finalización). Las herramientas de la clase 3 buscan "la primera casilla sin marcar" para saber qué fase sigue. Con cuatro casillas por fase, tomarían "Objetivo" de la fase 1 como si fuera una fase. Con una casilla por fase, cada casilla es una fase y marcarla quiere decir "esta fase está cerrada".
> 2. **Dos historias nuevas:** Usuarios y roles (antes de MDA-2) y Avisos por mail (después de MDA-2).
> 3. **MDA-2 partida en dos:** 2a Asignar y reasignar, y 2b Responder.
> 4. **MDA-3 aclara que "cerrar" y "finalizar" son lo mismo.**
> 5. **Tres historias nuevas (2026-12-18):** MDA-10 Horario hábil, MDA-8 Línea de tiempo y notas internas, y MDA-9 Esperando al cliente. Los números son propuestos: estas historias no están en el backlog del curso.

Fases en el orden de [README.md](../../README.md). La casilla sigue en `[ ]` mientras la fase no está cerrada. Escribir el spec no la marca. Una fase está cerrada cuando su comportamiento está hecho, cada criterio R tiene al menos un test y el cambio entró por Merge Request con revisión humana.

No hay URL de Jira en el encargo. La trazabilidad apunta al ancla de la historia en el README.

## Fases

- [ ] **MDA-1 Crear y consultar tickets.** Terminar el código contra el spec nuevo: [propuesta de spec](../historias/mda-1-crear-consultar/spec.md). Historia: [MDA-1](../../README.md#mda-1-crear-y-consultar-tickets).
- [ ] **Usuarios y roles** (historia nueva). Login, roles admin y soporte, y el admin mantiene a las personas de soporte. Spec: a escribir.
- [ ] **MDA-2a Asignar y reasignar.** R1 a R5, R11 y R12 de mi [borrador de MDA-2](../historias/mda-2-asignar-responder/spec.md). Historia: [MDA-2](../../README.md#mda-2-asignar-y-responder).
- [ ] **MDA-2b Responder.** R6 a R10 de mi [borrador de MDA-2](../historias/mda-2-asignar-responder/spec.md). Historia: [MDA-2](../../README.md#mda-2-asignar-y-responder).
- [ ] **Avisos por mail** (historia nueva). Mail a la persona de soporte cuando se le asigna un ticket. Spec: a escribir.
- [ ] **MDA-3 Cerrar (finalizar) tickets.** Incluye la resolución final para el cliente y reabrir. Spec: [borrador](../historias/mda-3-cerrar/spec.md). Historia: [MDA-3](../../README.md#mda-3-cerrar-tickets).
- [ ] **MDA-4 SLA por prioridad.** Usa la fecha de primera respuesta de MDA-2b. Spec: [borrador](../historias/mda-4-sla/spec.md). Historia: [MDA-4](../../README.md#mda-4-sla-por-prioridad).
- [ ] **MDA-10 Horario hábil** (historia nueva). Los plazos corren solo en horario hábil; reemplaza el tiempo corrido de MDA-4. Spec: [borrador](../historias/mda-10-horario-habil/spec.md).
- [ ] **MDA-5 Escalar de nivel (1, 2 y 3).** Spec: [borrador](../historias/mda-5-escalar/spec.md). Historia: [MDA-5](../../README.md#mda-5-escalar-de-nivel-1-2-y-3).
- [ ] **MDA-6 SLA vencido: marcar y avisar.** Depende de MDA-4 y MDA-5. Spec: [borrador](../historias/mda-6-sla-vencido/spec.md). Historia: [MDA-6](../../README.md#mda-6-sla-vencido-marcar-y-escalar).
- [ ] **MDA-7 Reportes para operaciones.** Spec: [borrador](../historias/mda-7-reportes/spec.md). Historia: [MDA-7](../../README.md#mda-7-reportes-para-operaciones).
- [ ] **MDA-8 Línea de tiempo y notas internas** (historia nueva). Notas que solo ve el equipo y tiempo por etapa. Spec: [borrador](../historias/mda-8-linea-de-tiempo/spec.md).
- [ ] **MDA-9 Esperando al cliente** (historia nueva). Pausa el plazo de resolución mientras se espera al cliente. Depende de MDA-10. Spec: [borrador](../historias/mda-9-espera-cliente/spec.md).
