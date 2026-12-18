# PR — Replanning del backlog para llegar a MDA-6

> Borrador del PR, para entender cómo se arma y para usarlo cuando el grupo apruebe. **Todavía no está abierto en GitHub.**

**Desde:** una rama nueva, por ejemplo `replanning-mda-6`, que cambie solo `specs/backlog.md` copiando [backlog.md](backlog.md).
**Hacia:** `main`.
**Revisión:** otra persona del grupo. La constitución pide Merge Request con revisión humana, así que no lo aprueba quien lo abre.

## Qué cambia

- **El orden del backlog:** MDA-1 → MDA-11 (nueva) → MDA-4 → MDA-5 → MDA-6.
- **Fases diferidas, sin renumerar:** MDA-2, MDA-3 y MDA-7, cada una con una línea que dice por qué.
- **Una casilla por fase**, en lugar de cuatro.
- **No se tacha ninguna fase,** porque ninguna tiene merge.

Archivo que cambia: `specs/backlog.md`. Nada más.

## Por qué

El objetivo es llegar a MDA-6 (SLA vencido), que depende de MDA-1, MDA-4 y MDA-5. El detalle, fase por fase, está en [replanning-propuesta.md](replanning-propuesta.md).

| Fase | Decisión |
|---|---|
| MDA-1 | Queda abierta: tiene tests, pero no tiene merge ni revisión |
| MDA-11 (nueva) | Se parte de MDA-1, para conservar los tickets entre reinicios |
| MDA-4, MDA-5 | Siguen, en ese orden |
| MDA-6 | Es la meta |
| MDA-2, MDA-3, MDA-7 | Se difieren |

## Qué tiene que decidir quien revisa

1. ¿MDA-11 va como historia nueva o como un criterio dentro de MDA-4?
2. ¿Aceptamos que, sin MDA-2 y MDA-3, un ticket vence aunque se haya atendido por fuera?
3. ¿Pasamos a una casilla por fase?
4. MDA-6: ¿marcar y escalar, como dice la historia, o marcar y avisar, como propongo desde UX?

## Cómo revisarlo

- Mirá solo `specs/backlog.md`.
- Comprobá que no cambió ningún número de historia.
- Comprobá que ninguna casilla quedó marcada.
- Comprobá que cada fase diferida tiene su motivo.

## Después del merge

- Abrir el PR de revisión de MDA-1, para poder cerrarla.
- Escribir el spec de la próxima fase: MDA-11, o MDA-4 si el grupo no quiere MDA-11.
