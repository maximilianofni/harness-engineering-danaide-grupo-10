---
name: siguiente-fase
description: Arranca la próxima fase del backlog del grupo 10. Toma la primera fase sin marcar de specs/backlog.md, crea la rama MDA-n-<slug>, entrevista al equipo y escribe specs/NNN-<slug>/spec.md con criterios EARS en castellano. Usar cuando el equipo pide "¿qué sigue?", "arrancá la próxima fase" o "spec de la fase siguiente".
disable-model-invocation: true
---

# Siguiente fase (adaptada por Cami para el grupo 10)

> **Propuesta.** Copia de la skill de `referencia/clase-03` con los cambios marcados **[Grupo 10]**. Iría en `.cursor/skills/siguiente-fase/SKILL.md` cuando el grupo la apruebe.

Arranca una fase nueva, del backlog al spec. **No planifica ni escribe código**: termina cuando el
spec está escrito y el equipo lo revisó.

## Pasos

1. **Fase.** Leer `specs/backlog.md`. La fase es la primera casilla sin marcar (`- [ ]`). Anotar su
   historia `MDA-n` y su título. Si la fase anterior tiene una rama abierta sin mergear, avisar y
   frenar.
   **[Grupo 10]** Si la casilla sin marcar no nombra una historia `MDA-n` (por ejemplo, «Objetivo.»),
   el backlog todavía tiene cuatro casillas por fase: frenar y avisar que primero hay que pasar a una
   casilla por fase. Ver la [propuesta de backlog](../../../clase-02-mda-2/backlog-propuesta.md).
2. **Historia.** Leer la historia `MDA-n`:
   - si está conectado el MCP de GitHub, leer el issue cuyo título empieza con `MDA-n`;
   - si no, leer la sección **«Historias de Jira»** del `README.md`. **[Grupo 10]** Así se llama en
     este repo.
3. **Rama.** Desde `main`, actualizada con `git pull`: `git switch -c MDA-n-<slug>` (slug corto en
   minúsculas, con guiones; ejemplo: `MDA-1-tickets`). Si no está claro cuál es la rama base,
   preguntar.
4. **Contexto.** Leer `constitution.md` y los specs de las fases ya cerradas, para no repetir lo que
   ya está acordado ni contradecirlo.
5. **Entrevista.** Hacer **una pregunta por vez**, como máximo cinco, solo sobre lo que la historia
   no resuelve. Las preguntas de stack van a la constitución y las de diseño técnico van al plan:
   no se preguntan acá.
   **[Grupo 10]** Una de las preguntas es para UX: **quién usa esta función y qué necesita ver o
   decidir**. Las decisiones de pantalla (un select, una bandeja, un texto) no van al spec: se anotan
   en una nota de UX aparte y el spec la enlaza. Si hay diseño en Figma, el spec cita el link del
   frame en el contexto.
6. **Spec.** Escribir `specs/NNN-<slug>/spec.md` (NNN = siguiente número libre en `specs/`).
   **[Grupo 10]** Con la estructura que pide la constitución (sección 3), en castellano:

   ```markdown
   # MDA-n — <título>

   Este spec sigue constitution.md. Describe el comportamiento. No elige stack.

   Historia: <link al issue o al README>.

   ## 1. Contexto
   ## 2. Historias de usuario
   ## 3. Criterios de aceptación
   - R1. Cuando <evento>, el sistema deberá <resultado>.
   ## 4. Fuera de alcance
   ## 5. Preguntas abiertas
   ## 6. Trazabilidad
   ```

   Un solo «deberá» por criterio, en formato EARS: «Cuando…», «Mientras…», «Si… entonces…»,
   «Donde…» o «El sistema deberá…». Ids `R1`, `R2`, ... correlativos. Sin endpoints, códigos HTTP ni
   formato de error. Si un criterio no se puede testear, reescribirlo o pasarlo a «Preguntas
   abiertas».
7. **Backlog.** En la línea de la fase en `specs/backlog.md`, sumar `→ [spec](NNN-<slug>/spec.md)`.
   No marcar la casilla: eso lo hace `cerrar-fase`.
8. **Cierre.** Mostrar el spec y la lista de preguntas abiertas. Commit
   `MDA-n: spec de <título>` y **frenar**. El plan arranca cuando una persona del equipo aprueba el
   spec.

## Tamaño

Si el spec pasa de unos 12 criterios, proponer partir la fase en dos y anotar la segunda en el
backlog, debajo de la actual.
