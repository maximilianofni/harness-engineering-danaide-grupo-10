# Replanning después de MDA-1 (propuesta)

Propuesta de Cami para la tarea 2 de la clase 2: las cuatro preguntas del replanning con el setlist en pantalla. Nada de esto cambia `specs/backlog.md` ni `constitution.md` del grupo. Las versiones propuestas están en [proyecto/](../../proyecto/): [constitución](../../proyecto/constitucion-propuesta.md) y [backlog](../../proyecto/backlog-propuesta.md).

Fuentes: [specs/backlog.md](../../../specs/backlog.md), [specs/001-tickets/pr.md](../../../specs/001-tickets/pr.md), mi [propuesta del spec de MDA-1](../../historias/mda-1-crear-consultar/spec.md) y el [borrador de MDA-2](../../historias/mda-2-asignar-responder/spec.md).

## Qué pasó en MDA-1

- El grupo implementó MDA-1 en siete tareas con tests (16 en verde según `pr.md`), pero contra la versión vieja del spec.
- Mi propuesta del spec lo cerró después (ver [mi propuesta de MDA-1](../../historias/mda-1-crear-consultar/spec.md)): ahora pide título, cliente, categoría, prioridad, filtros, buscador y que los tickets sobrevivan a un reinicio.
- El PR de MDA-1 no está mergeado y la fase no está tachada en el backlog.
- `pr.md` marca un desvío de la constitución: los tickets se guardan en memoria (D1), aunque la constitución eligió PostgreSQL.

## 1. ¿El próximo tema es el que va?

**Todavía no.** La clase pide "división limpia": no empezar un tema con el anterior a medio mergear. Primero hay que terminar MDA-1 contra el spec nuevo (plan, tareas, tests, código y PR), tacharla y mergearla.

Después sí sigue MDA-2. El borrador ya está escrito para que el equipo lo revise mientras tanto.

## 2. ¿Partir o juntar alguno?

- **Partir MDA-2 en dos fases.** El borrador tiene 12 criterios, justo en el límite. Propuesta:
  - MDA-2a Asignar y reasignar (R1 a R5, R11 y R12).
  - MDA-2b Responder (R6 a R10).
- **Sumar una historia nueva antes de MDA-2a: Usuarios y roles.** Login y dos roles: admin, que mantiene a las personas de soporte, y soporte, a quien se le asignan tickets. MDA-2 la necesita para saber a quién se asigna y quién responde.
- **Sumar una historia nueva después de MDA-2: Avisos por mail.** Mail a la persona de soporte cuando se le asigna un ticket.
- **MDA-3 absorbe "finalizado".** El estado `finalizado` que pidió el equipo es lo mismo que cerrar un ticket. Conviene renombrar la fase como "Cerrar (finalizar) tickets" para que no queden dos palabras para lo mismo.

## 3. ¿Qué le faltó a la constitución?

1. **El ciclo de vida del ticket.** Los estados (`abierto`, `asignado`, `respondido`, `finalizado`) los van a usar MDA-2, 3, 5, 6 y 7. Vale para todos los temas: conviene que la constitución los nombre una vez y cada spec los use.
2. **Identificar a las personas.** "Solo la persona asignada responde" no se puede garantizar sin saber quién es quién, y la constitución dice que no hay autenticación. Propuesta: login con dos roles, admin y soporte.
3. **Los datos de las personas usuarias también son datos personales.** La constitución pide datos sintéticos; conviene decir que también aplica a nombres y mails de usuarios.
4. **El desvío de la persistencia.** La constitución dice PostgreSQL y el código guarda en memoria. O se corrige el código o se cambia la constitución, pero no pueden contradecirse.
5. **La interfaz no está en ningún lado.** El proyecto es una API, pero el equipo ya decide cosas de pantalla (un select para la prioridad, una bandeja "Mis tickets"). Falta acordar si hay una historia de interfaz o si esas decisiones quedan como notas de UX fuera del spec.
6. **Una integración externa.** El aviso por mail sería la primera, y la constitución dice que no hay ninguna.

## 4. ¿Qué conviene empaquetar?

Lo que se le pidió al agente más de dos veces (insumo para la lista de la clase 3):

- "Preguntame antes de escribir, y esperá mi respuesta."
- "Un criterio, un test, con el id en el nombre."
- "Un solo 'deberá' por criterio y nada de stack en el spec."
- "Si algo es del spec, avisame y no lo cambies."

La rama `referencia/clase-03` ya trae dos skills que cubren esto (`siguiente-fase` y `cerrar-fase`).

**Ojo con el formato del backlog.** Hoy cada fase tiene cuatro casillas con el mismo texto. Esas skills toman "la primera casilla sin marcar", así que conviene pasar a una casilla por fase antes de usarlas.

## Propuestas que salen de este replanning

- [Propuesta de constitución](../../proyecto/constitucion-propuesta.md): usuarios y roles, datos sintéticos de usuarios, el mail como integración, los estados del ticket y una casilla por fase.
- [Propuesta de backlog](../../proyecto/backlog-propuesta.md): una casilla por fase, las dos historias nuevas y MDA-2 partida en dos.
