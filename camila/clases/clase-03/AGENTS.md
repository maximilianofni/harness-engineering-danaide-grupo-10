# AGENTS.md · Mesa de Ayuda (propuesta de Cami)

API de tickets de soporte con SLA y escalamiento. Los acuerdos del proyecto están en [constitution.md](../../../constitution.md): leela antes de proponer cambios.

## Dónde está cada cosa

| Ruta | Qué es | Cuándo leerlo |
|---|---|---|
| `README.md` | El encargo y las historias MDA-1 a MDA-7 | Al empezar una fase |
| `constitution.md` | Acuerdos: stack, calidad, datos, forma de trabajo | Antes de escribir un spec o un plan |
| `specs/backlog.md` | Fases en orden, una por historia | Para saber qué fase sigue |
| `specs/NNN-<slug>/spec.md` | Criterios EARS `R<n>` de la fase | Antes de tocar código |
| `specs/NNN-<slug>/plan.md`, `tasks.md` | Cómo se implementa y en qué tareas | Al implementar |
| `specs/NNN-<slug>/pr.md` | Texto del PR y decisiones (D1, D2…) | Al cerrar la fase |
| `mesa_de_ayuda/` | Código: `routes`, `schemas`, `service`, `repository` | Al implementar |
| `tests/` | Un archivo por criterio: `test_r<n>_*.py` | Al implementar y al revisar |
| `.cursor/skills/` | `siguiente-fase` y `cerrar-fase` | Al arrancar o cerrar una fase |
| `.cursor/agents/revisor.md` | Revisor de solo lectura | Antes de abrir cada PR |

## Cómo se corre

- Instalar: `pip install -r requirements.txt` (Python 3.12).
- Tests: `pytest` desde la raíz (`pytest.ini` ya apunta a `tests/`).
- Cobertura: `pytest --cov=mesa_de_ayuda`.
- Lint: no hay. La constitución no lo define.
- App: todavía no hay comando. `create_app()` está en `mesa_de_ayuda/app.py`, pero falta el servidor en `requirements.txt`. Preguntar antes de agregarlo.

## Cómo trabajamos

- Una fase por vez, en el orden del backlog. No se abre la siguiente con la anterior sin mergear.
- Rama por fase: `MDA-<n>-<slug>` desde `main` (ejemplo: `MDA-1-tickets`).
- Antes de escribir: preguntar lo que no está claro y esperar la respuesta.
- Spec antes que código. El spec no nombra stack, endpoints ni códigos HTTP.
- Un criterio, un test: `test_r<n>_<qué verifica>`. Primero el test en rojo.
- Un commit por tarea: `MDA-<n> T<k>: <qué hace>`.
- PR al `main` del fork (no al repo de la cursada), con la tabla criterio → test, revisado por otra persona del grupo.
- Si algo del código contradice el spec, avisar. No cambiar el spec por cuenta propia.

## Qué no se toca

- `main`: nunca push directo.
- Un test que falla no se modifica para que pase, ni se saltea.
- `constitution.md` y specs de fases cerradas: solo con acuerdo del grupo.
- `.env` y secretos: no se leen ni se versionan.
- Datos reales: todo es sintético, también nombres y mails de personas.
- Commit, merge o push: solo con autorización explícita.
