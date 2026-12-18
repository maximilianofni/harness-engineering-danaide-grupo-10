# Propuesta de replanning para llegar a MDA-6

Es una propuesta para revisar. **No se editó ningún archivo**: ni el backlog del grupo ni una copia.

## Resumen

| Fase | Decisión | Por qué, en una línea |
|---|---|---|
| MDA-1 Crear y consultar | **No se tacha: falta el merge** | Tiene código y un test por criterio, pero entró a `main` con commits directos, sin PR ni revisión humana. |
| MDA-2 Asignar y responder | **Se difiere** | MDA-6 marca y escala por fecha; asignar y responder no hacen falta para eso. |
| MDA-3 Cerrar | **Se difiere** | Mientras no haya cierre, todo ticket abierto puede vencer, y MDA-6 funciona igual. |
| MDA-4 SLA por prioridad | **Sigue, es la próxima fase** | Da los vencimientos que MDA-6 compara con la hora actual. Suma la prioridad, que el spec de MDA-1 dejó para MDA-4. |
| MDA-5 Escalar de nivel | **Sigue, después de MDA-4** | MDA-6 escala, así que necesita que exista el nivel y la acción de escalar. |
| MDA-6 SLA vencido | **Es la meta** | Depende de MDA-1, MDA-4 y MDA-5. |
| MDA-7 Reportes | **Se difiere** | No es necesaria para MDA-6, y el cumplimiento de SLA necesita respuestas y cierres (MDA-2 y MDA-3). |
| Nueva: MDA-11 Conservar tickets entre reinicios | **Se parte de MDA-1 (recomendada, la decide el grupo)** | Un plazo de horas o días no se puede vigilar si los tickets se pierden al reiniciar. |

Orden propuesto: **MDA-1 (cerrar con revisión) → MDA-11 → MDA-4 → MDA-5 → MDA-6**. Quedan diferidas MDA-2, MDA-3 y MDA-7, sin cambiarles el número.

## Detalle por fase

### MDA-1 · no se tacha

- **Lo que tiene:**
  - el spec `specs/001-tickets/spec.md` con 5 criterios;
  - un archivo de tests por criterio (`tests/test_r1…` a `test_r5…`);
  - el código en `main`.
- **Por qué no se tacha:**
  - Los commits de MDA-1 entraron a `main` directo, sin merge: los únicos merges de `main` son del repo del curso.
  - El fork no tiene ningún PR de MDA-1: el único es el #1, "Gates del grupo", y está abierto.
  - El propio `specs/001-tickets/pr.md` dice "listo para revisión humana. No se hizo merge ni push".
  - El prompt dice "no taches nada que no tenga merge", y la constitución pide Merge Request con revisión humana.
- **Para cerrarla:** que otra persona del grupo revise MDA-1 con un PR, y recién ahí marcar la casilla.
- **Otro bloqueo:** cada fase tiene 4 casillas, ninguna con el nombre de la historia, así que no está claro qué casilla se tacha. Propuesta: una casilla por fase.

### MDA-2 y MDA-3 · se difieren

- Difiere MDA-2 porque MDA-6 marca y escala por fecha, y para eso no hace falta asignar ni responder.
- Difiere MDA-3 por la misma razón: sin cierre, todo ticket abierto cuenta como "todavía puede vencer".
- **Consecuencia que hay que aceptar:** hasta que lleguen MDA-2 y MDA-3, un ticket vence aunque alguien lo haya atendido por fuera del sistema. Cuando entren, sus specs tienen que sumar que responder cumple la 1ª respuesta y que cerrar cumple la resolución.

### MDA-4 · próxima fase

- El spec de MDA-1 del grupo dice en "Fuera de alcance": "Prioridad y vencimientos. Historia MDA-4". Entonces MDA-4 incluye cargar la prioridad al crear el ticket.
- **No hace falta partirla:** la prioridad, sus valores válidos, el rechazo de una prioridad inválida y los dos vencimientos entran en menos de 12 criterios.

### MDA-5 · después de MDA-4

- MDA-6 escala, así que necesita que el ticket tenga nivel y que escalar exista.
- **Sin MDA-2, escalar solo cambia el nivel:** todavía no hay personas asignadas. La constitución no define roles, así que el spec de MDA-5 tiene que preguntar quién puede escalar.

### MDA-6 · la meta

- El backlog del grupo dice "marcar el ticket y escalarlo", y este replanning lo respeta tal cual.
- Ojo: en mi propuesta de UX planteo "marcar y avisar al admin, sin escalar solo" ([historias/mda-6-sla-vencido](../../historias/mda-6-sla-vencido/spec.md)). Es una decisión del grupo y de Martín, no de este replanning.

### MDA-7 · se difiere

- No es necesaria para MDA-6.
- El cumplimiento de SLA solo se puede medir cuando existan la respuesta (MDA-2) y el cierre (MDA-3).

### MDA-11 (nueva) · conservar tickets entre reinicios

- **Se parte de MDA-1.** Su R4 pide conservar el ticket "mientras esté creado", y el código lo cumple en memoria: si el sistema se reinicia, los tickets se pierden.
- **Por qué hace falta para MDA-6:** los vencimientos son de horas o días, y un reinicio borraría los tickets que había que marcar. Además, la constitución confirma PostgreSQL, y hoy no se usa.
- **Por qué el número 11:** no renumera nada. Usa el siguiente número libre después de los que ya propuse en mi carpeta (MDA-8, 9 y 10), para que no se pisen.
- **Alternativa,** si el grupo no la quiere como historia: sumar un criterio a MDA-4 ("los tickets y sus vencimientos se conservan después de un reinicio").

## Cómo quedaría el backlog si el grupo lo aprueba

Es solo una vista previa: **no está aplicada en ningún archivo**.

```
- [ ] MDA-1 Crear y consultar tickets   (pendiente: PR con revisión humana)
- [ ] MDA-11 Conservar tickets entre reinicios   (nueva, partida de MDA-1)
- [ ] MDA-4 SLA por prioridad   (incluye la prioridad)
- [ ] MDA-5 Escalar de nivel
- [ ] MDA-6 SLA vencido: marcar y escalar
Diferidas:
- [ ] MDA-2 Asignar y responder   (MDA-6 no la necesita; al entrar, responder cumple la 1ª respuesta)
- [ ] MDA-3 Cerrar tickets   (MDA-6 no la necesita; al entrar, cerrar cumple la resolución)
- [ ] MDA-7 Reportes para operaciones   (necesita MDA-2 y MDA-3 para medir cumplimiento)
```

Nada queda tachado, porque ninguna fase tiene merge.

## Lo que tiene que decidir el grupo

1. ¿Se revisa MDA-1 con un PR para poder cerrarla?
2. ¿MDA-11 va como historia nueva o como un criterio dentro de MDA-4?
3. ¿Aceptamos que, sin MDA-2 y MDA-3, un ticket vence aunque se haya atendido por fuera?
4. ¿Pasamos a una casilla por fase?
5. MDA-6: ¿marcar y escalar, como dice la historia, o marcar y avisar, como propongo desde UX?
