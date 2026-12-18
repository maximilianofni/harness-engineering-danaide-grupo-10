# Clase 4 · Verificación, evals y harness seguro

Es mi parte del laboratorio, hecha en mi carpeta. **No toca nada del grupo:** ni la rama `gates` ni su PR #1, ni `.cursor/`, `.github/` o `docs/`.

## Qué pedía el laboratorio

| Parte | Qué pedía | Cómo está en el grupo | Qué hice yo |
|---|---|---|---|
| 1 · Traer el kit, abrir el PR y leer el rojo | Rama `gates`, el kit de la clase 4 y un PR en borrador al `main` del fork | **Hecho por el grupo:** rama `gates`, PR #1 "Gates del grupo: kit de la clase 4", con `COMANDO_TESTS` completo y `.env` en `.gitignore`. Los 4 checks dieron **verde**. El PR sigue abierto, sin merge | Revisé el PR y sus checks, y corrí la eval del kit sobre mis 10 specs ([resultado-eval.md](resultado-eval.md)) |
| 2 · Un hook propio | Elegir una regla, el evento, si falla abierto o cerrado, y mostrar el plan antes de escribir | Sin hacer | El plan de dos hooks ([hook-propio.md](hook-propio.md)) y el Hook 1, datos sintéticos, escrito con sus tests en [hooks/](hooks/). Falta que alguien con Python corra los tests |
| 3 · El checklist | Las ocho filas, con cómo se resuelve cada control y dónde está | La plantilla está vacía en la rama `gates` | Lo completé con el estado real del repo y marqué lo pendiente con quién ([checklist-harness-seguro.md](checklist-harness-seguro.md)) |

## Lo más importante que encontré

1. **Los gates todavía no protegen `main`.** Están en la rama `gates` y el PR #1 no tiene merge. Hasta que se integre, ningún PR al `main` corre los gates, tampoco uno mío.
2. **El hook `spec_primero` frenaría mi trabajo de diseño.** Deja editar libremente los `.md`, `specs/`, `docs/` y `.cursor/`, pero no los `.html`. Como mi rama no lleva la clave MDA-n, con el kit activo en Cursor el agente no podría editar los prototipos de `camila/`. Propongo un ajuste en [hook-propio.md](hook-propio.md).
3. **La eval mide forma, no sentido.** Mis 10 specs y el del grupo sacan 100/100. Eso no quiere decir que sean igual de buenos: el de MDA-1 del grupo tiene 5 criterios muy generales y saca el mismo puntaje. Es justo lo que dice la clase.
4. **El control más débil es "datos personales":** hoy vive solo en una instrucción, la de la constitución ("solamente datos sintéticos"). Es el que propongo reforzar con un hook.

## Respuesta a la pregunta de cierre

> Si mañana el agente commitea una clave en uno de sus repos, ¿en qué capa la frenarían hoy, y en cuál les gustaría?

- **Hoy, en `main`:** solo en la revisión humana, porque los gates no tienen merge. El hook `comandos` tampoco está activo en `main`.
- **Con el PR #1 integrado:** el gate de gitleaks la frena en el PR, pero la clave ya estaría en la historia de la rama.
- **Lo que me gustaría:** frenarla antes, en un hook en la máquina de quien trabaja, y además en el gate, porque el hook solo actúa donde está instalado.
