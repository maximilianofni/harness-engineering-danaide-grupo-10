---
name: cerrar-fase
description: Cierra la fase en curso del grupo 10. Verifica que cada criterio R<n> del spec tenga su test y que los tests pasen, marca la casilla en specs/backlog.md, arma el PR al main del fork con la tabla de trazabilidad y propone el replanning. Usar cuando el equipo dice "cerrá la fase", "armá el PR" o "terminamos MDA-n".
disable-model-invocation: true
---

# Cerrar fase (adaptada por Cami para el grupo 10)

> **Propuesta.** Copia de la skill de `referencia/clase-03` con los cambios marcados **[Grupo 10]**. Iría en `.cursor/skills/cerrar-fase/SKILL.md` cuando el grupo la apruebe. El script `verificar_cierre.py` del kit no necesita cambios: su comando de tests, `python -m pytest tests -q`, ya coincide con el `pytest.ini` del grupo.

Lleva una fase terminada hasta el PR. **No mergea**: el merge lo hace una persona del grupo después
de revisar.

## Antes de empezar **[Grupo 10]**

El verificador marca **una** casilla sin marcar que nombre la historia (`- [ ] … MDA-1 …`). Hoy el
backlog del grupo tiene cuatro casillas por fase y ninguna nombra la historia, así que el verificador
termina con «se esperaba una casilla abierta de MDA-1; encontradas: 0». Antes de usar esta skill, el
grupo tiene que pasar a una casilla por fase: ver la
[propuesta de backlog](../../../clase-02-mda-2/backlog-propuesta.md).

## Pasos

1. **Fase.** Sacar la historia `MDA-n` del nombre de la rama (por ejemplo, `MDA-1-tickets`) y buscar
   su spec en `specs/*/spec.md`. Si no hay spec, frenar: sin spec no hay fase que cerrar.
2. **Verificación.** Ejecutar `python .cursor/skills/cerrar-fase/verificar_cierre.py`. Este comando
   identifica la fase y el spec, corre los tests, comprueba un test aprobado por cada criterio y
   recién entonces marca la casilla del backlog. No marques la casilla por otra vía.
3. **Si dice «NO SE CIERRA».** Mostrar su salida: qué criterios tienen test y cuáles no, o por qué
   no corrieron los tests. Para los criterios sin test, proponer el nombre de cada test
   (`test_r<n>_<qué verifica>`) sin escribirlos: se escriben solo con OK explícito, y después se
   vuelve al paso 2. **Terminar ahí:** no marcar la casilla y no preparar ni abrir un PR de cierre,
   aunque pidan anotar los faltantes en el PR.
4. **Backlog.** La casilla la marca el verificador solo cuando todos los controles pasaron. Verificar
   el diff antes de seguir. La correspondencia por nombre no prueba que un test sea correcto: el
   revisor debe leerlo y compararlo con el criterio.
5. **PR.** **[Grupo 10]** Partir del `specs/NNN-<slug>/pr.md` de la fase, que ya tiene la tabla de
   trazabilidad y las decisiones (D1, D2…). El cuerpo del PR lleva:
   - historia y link al spec;
   - la tabla criterio → test;
   - decisiones y desvíos: lo que el código descubrió y el spec no decía, y qué se hizo;
   - qué tiene que mirar quien revisa.

   **[Grupo 10]** El PR va contra `main` de `maximilianofni/harness-engineering-danaide-grupo-10`,
   no contra el repo de la cursada:
   `gh pr create --repo maximilianofni/harness-engineering-danaide-grupo-10 --base main --title "MDA-n: <título>" --body-file <archivo>`.
   Si no hay `gh`, mostrar el cuerpo para pegarlo y recordar que en la web la *base repository* es
   el fork.
6. **Replanning.** Releer las fases que siguen en el backlog y proponer cambios de orden o de tamaño,
   con una línea de por qué. No cambiar el backlog sin OK del equipo.
