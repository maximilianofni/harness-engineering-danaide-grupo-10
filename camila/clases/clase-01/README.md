# Clase 1 · Actividad 1 · MDA-1 Crear y consultar tickets

Fecha: 2026-12-11 · Commit: [fdd8d69](https://github.com/maximilianofni/harness-engineering-danaide-grupo-10/commit/fdd8d69)

## Qué pedía la actividad

Cerrar las preguntas abiertas del spec de MDA-1 y dejar listos la constitución y el backlog.

## Qué hice

Mi propuesta del spec está en la carpeta de la historia: [historias/mda-1-crear-consultar/spec.md](../../historias/mda-1-crear-consultar/spec.md), tal como quedó el 2026-12-11. El spec del grupo, [specs/001-tickets/spec.md](../../../specs/001-tickets/spec.md), queda sin cambios hasta que el grupo apruebe la propuesta.

- **Respondí las 7 preguntas abiertas** con el equipo y las dejé anotadas en el spec.
- **Reescribí los criterios.** Quedaron 12, en formato EARS, cada uno con un solo "deberá" y sin stack:
  - **Crear (R1 a R4):** título, cliente, categoría, prioridad y descripción son obligatorios. Las prioridades válidas son `baja`, `media`, `alta` y `urgente`. Si falta algo, se rechaza sin guardar.
  - **Obtener (R5 y R6):** se busca un ticket por su identificador; si no existe, el sistema avisa.
  - **Listar y buscar (R7 a R11):**
    - del más reciente al más antiguo;
    - filtros por prioridad, cliente y categoría, sin distinguir mayúsculas en cliente y categoría;
    - búsqueda por parte del título, combinable con los filtros;
    - una prioridad que no existe se rechaza;
    - si no hay resultados, devuelve una lista vacía.
  - **Conservar (R12):** los tickets siguen existiendo después de un reinicio.
- **Actualicé "Fuera de alcance" y "Trazabilidad".**
- **Para el backlog propongo agregar el enlace al spec** en la fase MDA-1 de [specs/backlog.md](../../../specs/backlog.md), cuando el grupo apruebe la propuesta.
- **La constitución no necesitó cambios.**

## Decisiones de UX

- La prioridad se elige con un select de cuatro opciones fijas. Así no hay prioridades inventadas y el filtro siempre coincide.
- El listado muestra primero lo más reciente, que es lo que soporte necesita atender.
- El buscador acepta parte del título y no distingue mayúsculas: quien busca no recuerda el título exacto.

## Para ver

- [Los cambios, línea por línea](https://github.com/maximilianofni/harness-engineering-danaide-grupo-10/commit/fdd8d69)
- [Simulación visual del spec](https://claude.ai/artifact/VGMnVHnCk2cXWu1Jfyu52n). Es privada: hay que compartirla para que otros la vean. El archivo está en la carpeta de la historia: [simulacion.html](../../historias/mda-1-crear-consultar/simulacion.html) (se descarga y se abre en el navegador).

## Lo que falta

El código y los tests del grupo siguen la versión anterior del spec: el ticket solo tiene título y descripción, se guarda en memoria y el listado sale del más antiguo al más reciente. Actualizar el plan, los tests y el código es trabajo de la clase 2.
