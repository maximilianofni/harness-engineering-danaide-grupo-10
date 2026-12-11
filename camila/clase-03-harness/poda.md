# La poda del AGENTS.md

Propuesta de Cami para la parte 1 del laboratorio de la clase 3. Cada línea del primer borrador pasó por las tres preguntas de la clase:

1. **¿Es constitución?** Va a la constitución, y en el AGENTS.md queda el link.
2. **¿El agente lo deduce del código?** Sobra.
3. **¿Se cumple siempre?** Es candidata a hook: va a la lista de la clase 4.

## Qué taché

| Línea del borrador | Pregunta | Qué hice |
|---|---|---|
| El stack: Python 3.12, FastAPI, PostgreSQL, SQLite, pytest, Docker Compose | Es constitución | La saqué. Queda el link a `constitution.md` |
| Misión y stakeholders (Martín, Sofía, Lucía) | Es constitución | La saqué. Está en el README y en la constitución |
| Los estados del ticket y los roles | Es constitución | La saqué. Es mi [propuesta de constitución](../clase-02-mda-2/constitucion-propuesta.md), todavía sin aprobar |
| "Las rutas son `POST /tickets` y `GET /tickets/{id}`" | Se deduce del código | La saqué. Está en `routes.py` |
| "El repositorio guarda en memoria" | Se deduce del código | La saqué. Está en `repository.py` y en la decisión D1 de `pr.md` |
| "Pydantic valida las entradas" | Se deduce del código | La saqué. Está en `schemas.py` |
| "El id es un UUID" | Se deduce del código | La saqué. Está en `service.py` |
| Formato de los criterios EARS | Es constitución | La saqué. Está en la sección 3 de la constitución |

## Lo que dejé

Solo lo que el agente no puede saber leyendo el código: dónde está cada cosa y cuándo leerla, los comandos, cómo se llama una rama, cómo se escribe un commit, a dónde va el PR y qué no se toca. Quedó en 46 líneas, debajo del máximo de 60.

**La línea que se le repite al agente** (la que pide la clase):

> Antes de escribir: preguntar lo que no está claro y esperar la respuesta.

Se la pedí al agente en casi todas las tareas de las clases 1 y 2.

## Lo que no pude deducir del repo

- **Cómo se levanta la app.** Existe `create_app()`, pero `requirements.txt` no tiene servidor (por ejemplo, uvicorn) y no hay `docker-compose.yml`, aunque la constitución nombra Docker Compose. Lo dejé escrito como pendiente, para que el agente pregunte antes de agregarlo.
- **Lint.** La constitución dice que no hay. El plan de MDA-1 propone ruff y mypy, pero nadie lo confirmó.

## Candidatos a hook, para la clase 4

Líneas de "Qué no se toca" que tienen que cumplirse siempre, sin depender de que alguien se acuerde:

| Regla | Qué haría el hook |
|---|---|
| Nunca push directo a `main` | Bloquear `git push` a `main` |
| No leer `.env` ni secretos | Bloquear la lectura de `.env` y de archivos de credenciales |
| No modificar un test para que pase | Avisar cuando un commit cambia un `test_r<n>` y el código a la vez |
| Código solo en una rama de fase con spec | Es `spec_primero`, que ya viene en el kit |
| Datos sintéticos | Buscar mails y teléfonos con forma real en `tests/` y en los ejemplos |

## Los punteros

Para que todas las herramientas lean la misma fuente, hay un puntero por herramienta en [punteros/](punteros/):

- `agents.mdc`, que iría en `.cursor/rules/` con `alwaysApply: true`;
- `CLAUDE.md`, que iría en la raíz con `@AGENTS.md`.
