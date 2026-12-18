# Clase 5 · Paso 1: replanning del backlog para llegar a MDA-6

Es una prueba mía del prompt de la clase. La hice en mi carpeta y **no toca ningún archivo del grupo**: `specs/backlog.md`, `constitution.md` y `specs/` quedan como están. Tampoco toca mis propuestas anteriores en `proyecto/` ni en `historias/`.

## El prompt de la clase (diapositiva 34)

> Leé specs/backlog.md, constitution.md y los specs que ya existen. Proponé un replanning del backlog para llegar a MDA-6 (SLA vencido: marcar el ticket y escalarlo), que depende de MDA-1, MDA-4 y MDA-5. Para cada fase decí si queda tachada (tiene merge y tests), si se difiere (con una línea que diga por qué) o si se parte en una historia nueva. No renumeres historias existentes y no taches nada que no tenga merge. Mostrame la propuesta antes de editar el archivo.

La idea de la clase: **primero la propuesta, después la edición.** El replanning lo decide el grupo.

## Qué leí (estado de `main` del grupo al 2026-12-18)

- `specs/backlog.md`: 7 fases, cada una con 4 casillas `[ ]`. No hay ninguna marcada.
- `constitution.md`: todo cambio entra por Merge Request con revisión humana. La casilla se marca cuando el comportamiento y sus tests están hechos y el cambio entró así. Los stakeholders no definieron roles ni permisos.
- `specs/001-tickets/`: el único spec que existe (MDA-1), con plan, tareas y texto de PR.
- `tests/`: un archivo de tests por criterio de MDA-1 (R1 a R5) y uno de la base del proyecto.
- El historial de `main` y los PR de GitHub del fork.

## Resultado

| Archivo | Qué es |
|---|---|
| [replanning-propuesta.md](replanning-propuesta.md) | La propuesta, fase por fase: qué se tacha, qué se difiere y qué se parte |
| [backlog.md](backlog.md) | El backlog ordenado como quedaría si el grupo aprueba. Es una copia: el del grupo no cambió |
| [pr.md](pr.md) | El borrador del PR que llevaría este cambio a `main`, para cuando el grupo apruebe |
