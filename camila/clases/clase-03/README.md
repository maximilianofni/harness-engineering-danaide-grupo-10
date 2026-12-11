# Clase 3 · Harness de equipo

Fecha: 2026-12-11

## De qué trató la clase

El **harness** es todo lo que rodea al agente para que trabaje bien en este repo, con cualquiera del equipo y no solo con quien lo configuró. Viaja en el repo y se revisa en un PR, como el código.

- **AGENTS.md, el rider técnico.** Un mapa corto (la clase pide 60 líneas como máximo) que el agente lee en cada sesión: dónde está cada cosa, cómo se corre, cómo se trabaja y qué no se toca. **Enlaza** la constitución, no la copia: la constitución son los acuerdos; el AGENTS.md, cómo se trabaja.
- **Una sola fuente.** `AGENTS.md` y un puntero por herramienta: `.cursor/rules/agents.mdc` para Cursor y `CLAUDE.md` para Claude Code.
- **Regla, skill o comando.** Una regla aplica siempre; una skill es una tarea con pasos que se repite; un comando es un prompt con nombre.
- **Skills del kit.** `siguiente-fase` (del backlog al spec) y `cerrar-fase` (verifica un test por criterio, marca la casilla y arma el PR).
- **Subagente revisor.** Una "segunda escucha" de solo lectura: el que implementa no aprueba su propio trabajo.
- **MCP.** Conecta al agente con sistemas de afuera (GitHub, Jira, Figma), con permisos de solo lectura y el token fuera del repo.
- **Hook.** Convierte una instrucción en un freno: por ejemplo, `spec_primero` no deja escribir código sin spec.

Dato para UX (diapositiva 6): **Figma entra al circuito porque el spec cita el link del frame**, y los cambios de diseño pasan por PR.

## Qué pedía el laboratorio

1. Escribir el `AGENTS.md` del grupo y podarlo con tres preguntas.
2. Adaptar una skill del kit al repo del grupo y correrla.
3. Abrir un PR desde la rama `harness` al `main` del fork.

## Qué hice

Como acordamos, todo está en esta carpeta como propuesta: no creé la rama `harness`, no toqué la raíz del repo ni abrí PR.

| Archivo | Qué es |
|---|---|
| [AGENTS.md](AGENTS.md) | Mi propuesta de AGENTS.md: 46 líneas, cinco secciones, basada en el repo real del grupo |
| [poda.md](poda.md) | Qué taché y por qué, lo que no pude deducir del repo y los candidatos a hook para la clase 4 |
| [punteros/](punteros/) | `agents.mdc` y `CLAUDE.md`, que apuntan a la misma fuente |
| [skills/siguiente-fase/SKILL.md](skills/siguiente-fase/SKILL.md) | La skill adaptada al grupo, con una pregunta de UX en la entrevista |
| [skills/cerrar-fase/SKILL.md](skills/cerrar-fase/SKILL.md) | La skill adaptada al grupo, con el destino del PR del fork |
| [ensayo-cerrar-fase.md](ensayo-cerrar-fase.md) | Qué pasaría al correr `cerrar-fase` sobre MDA-1 |

## Lo que encontré

**Con el backlog actual del grupo, `cerrar-fase` no puede cerrar MDA-1.** El verificador busca una casilla que nombre `MDA-1`, y el backlog tiene cuatro casillas por fase sin la clave. Es el mismo problema que señalé en la clase 2: el arreglo es una casilla por fase.

## Lo que aporto desde UX

- En la entrevista de `siguiente-fase` sumé una pregunta fija: **quién usa la función y qué necesita ver o decidir**.
- Las decisiones de pantalla van en una nota de UX aparte, y el spec la enlaza. Si hay Figma, el spec cita el link del frame.

## Lo que queda para el grupo

- Decidir si toma esta propuesta para su rama `harness` y su PR, que tiene que revisar otra persona del grupo.
- Pasar el backlog a una casilla por fase antes de usar las skills.
- Definir cómo se levanta la app: falta el servidor en `requirements.txt`.
- Habilitar las Actions en el fork: la clase 4 arranca por ahí.
