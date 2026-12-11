# Ensayo de `cerrar-fase` sobre MDA-1

La clase pide contar en el PR "qué hizo la skill cuando la corrieron". **No la corrí**: en esta computadora no está Python instalado, y la skill marca el backlog del grupo, que no quiero tocar. Hice un **ensayo de escritorio**: seguí paso por paso lo que hace `verificar_cierre.py` del kit, leyendo el código, contra la rama `MDA-1-tickets` del grupo (la misma que `main` en specs y tests).

## Paso por paso

| Paso del verificador | Qué encuentra en el repo del grupo | Resultado |
|---|---|---|
| La rama identifica una fase `MDA-n` | `MDA-1-tickets` → `MDA-1` | Pasa |
| Hay un solo spec de MDA-1 | `specs/001-tickets/spec.md`, línea 1: `# MDA-1 — …` | Pasa |
| Criterios `R<n>` sin ids repetidos | R1 a R5 | Pasa |
| Cada criterio tiene un test con su id | R1: 4 tests · R2: 3 · R3: 3 · R4: 2 · R5: 2 | Pasa |
| Los tests corren y pasan | `pr.md` dice 16 tests en verde y 100% de cobertura. **No lo pude comprobar** | Sin verificar |
| Hay una casilla abierta que nombra `MDA-1` | Las cuatro casillas de la fase 1 dicen «Objetivo.», «Alcance.», «Resultado esperado.» y «Criterio de finalización.». Ninguna nombra MDA-1 | **Falla** |

## Lo que diría la skill

```
NO SE CIERRA: se esperaba una casilla abierta de MDA-1; encontradas: 0
```

Con el spec que tiene hoy el grupo, MDA-1 tiene un test por criterio. **Lo que frena el cierre es el formato del backlog**, no el código. Es lo mismo que anoté en el replanning de la clase 2, y por eso propuse [una casilla por fase](../../proyecto/backlog-propuesta.md).

## Si el grupo adopta mi propuesta del spec de MDA-1

Mi [propuesta de spec](../../historias/mda-1-crear-consultar/spec.md) tiene 12 criterios en lugar de 5, y cambia lo que piden los primeros (por ejemplo, R1 ahora exige cliente, categoría y prioridad). El verificador diría:

```
NO SE CIERRA: sin test aprobado: R6, R7, R8, R9, R10, R11, R12
```

Y aunque R1 a R5 tienen tests con ese nombre, verifican la versión vieja: el verificador los daría por buenos solo por el nombre. Por eso la skill dice que **el revisor tiene que leer cada test** y compararlo con el criterio.

## Para la descripción del PR (las dos líneas que pide la clase)

- **Qué tachamos en la poda:** el stack, la misión y el formato EARS (son constitución, quedó el link), y las rutas, el repositorio en memoria, la validación y el formato del id (se deducen del código).
- **Qué hizo la skill:** el ensayo de `cerrar-fase` sobre MDA-1 frena en el backlog: ninguna casilla nombra MDA-1. Primero hay que pasar a una casilla por fase.
