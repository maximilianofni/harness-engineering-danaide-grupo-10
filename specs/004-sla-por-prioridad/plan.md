# Plan de implementación — MDA-4 SLA por prioridad

Estado: propuesta revisable. Sigue [spec.md](spec.md), [constitution.md](../../constitution.md) y el backlog en [backlog.md](../backlog.md). Parte de lo construido en MDA-1 a MDA-3.

## A. Enfoque

MDA-4 extiende la API con los mismos módulos: rutas, schemas, servicio y repositorio en base de datos (PostgreSQL en ejecución, SQLite en tests). Las reglas de negocio viven en el servicio: qué prioridades valen, cómo se calcula el vencimiento, cuándo se puede cambiar la prioridad y qué plazo está vigente.

Rutas propuestas:

| Operación | Ruta | Criterios |
|---|---|---|
| Crear con prioridad | `POST /tickets` con `{"titulo": "...", "prioridad": "alta"}` | R1 a R3 |
| Cambiar la prioridad | `PUT /tickets/{id}/prioridad` con `{"prioridad": "critica"}` | R4 a R7 |
| Consultar los plazos | `GET /configuracion/plazos` | R8, R9 |
| Modificar un plazo | `PUT /configuracion/plazos/{prioridad}` con `{"horas": 6}` | R10 a R12 |
| Obtener y listar | `GET /tickets/{id}` y `GET /tickets` devuelven los datos nuevos | R13 |

Datos nuevos del ticket en las respuestas de la API:

```json
{
  "id": "…", "titulo": "…", "…": "…",
  "prioridad": "alta",
  "creado_en": "2026-12-16T13:00:00Z",
  "vence_en": "2026-12-16T21:00:00Z"
}
```

Respuesta de `GET /configuracion/plazos`:

```json
{"critica": 4, "alta": 8, "media": 24, "baja": 72}
```

Persistencia: dos tablas nuevas, `slas` (prioridad, creación y vencimiento de cada ticket) y `plazos` (plazos modificados). Las tablas anteriores no cambian. Por eso la creación automática de tablas (D10 de MDA-1) alcanza también para una base ya creada, y MDA-4 no necesita migraciones.

## B. Decisiones por defecto

Son propuestas revisables, no decisiones definitivas.

| ID | Decisión | Justificación | Alternativa descartada | Criterios cubiertos |
|---|---|---|---|---|
| D1 | Las prioridades se escriben en minúsculas y sin tilde: `baja`, `media`, `alta`, `critica`. Se comparan exacto. | Sin tilde, el valor se usa sin problemas en rutas y variables de entorno. Exacto, como responsables y motivos. | `crítica` con tilde. | R1, R2, R7, R11 |
| D2 | Los plazos por defecto entran por la variable de entorno `MESA_DE_AYUDA_PLAZOS_POR_DEFECTO`, con formato `critica=4,alta=8,media=24,baja=72`. Sin la variable se usan esos mismos valores, que fija el spec (R8). `.env.example` y `docker-compose.yml` la traen cargada. | La constitución pide configuración por entorno. El valor por defecto en el código es el del spec, igual que `DATABASE_URL` tiene uno. | Exigir la variable: sin ella no se podría crear ningún ticket. | R8 |
| D3 | El "apartado de configuración" son las rutas `/configuracion/plazos`. Un plazo modificado se guarda en la tabla `plazos` y reemplaza al de la variable de entorno. El plazo vigente es el guardado o, si no hay, el por defecto. | El cambio sobrevive a reinicios y no requiere redesplegar. | Modificar la variable de entorno: obliga a reiniciar la API. | R8 a R10 |
| D4 | El vencimiento se calcula al crear el ticket o al cambiar su prioridad, y se guarda. No se recalcula al consultar. | Así un cambio de plazo no altera los tickets existentes (R12). | Calcularlo al consultar con el plazo vigente: contradice R12. | R3, R4, R12 |
| D5 | Las horas de un plazo son un entero mayor que cero, en formato JSON de número. `0`, negativos, decimales y texto (`"6"`) → 422. | Evita conversiones implícitas. | Aceptar decimales. | R10, R11 |
| D6 | Códigos de rechazo. Ticket inexistente → 404. Prioridad faltante o fuera de la lista, plazo inválido → 422. Cambiar la prioridad de un ticket con respuesta → 409. Ningún rechazo modifica nada. | Mismo criterio que MDA-2 y MDA-3. | Usar 400 para todo. | R2, R5 a R7, R11 |
| D7 | Cambiar la prioridad y modificar un plazo responden 200: el ticket completo, o todos los plazos vigentes. | El cliente ve el resultado sin otra consulta. | Devolver solo un acuse. | R4, R10 |
| D8 | Tickets creados antes de MDA-4: devuelven `prioridad`, `creado_en` y `vence_en` en `null`. Cambiar su prioridad → 409, porque no hay fecha de creación desde la cual calcular. | No se inventan fechas. En el curso no hay datos reales previos. | Tomar la hora del cambio como creación: daría un vencimiento falso. | R4, R13 |
| D9 | El ticket y su registro en `slas` se guardan en la misma transacción. | No puede quedar un ticket sin prioridad por un error a mitad de camino. | Dos transacciones. | R1, R3 |
| D10 | Fechas y horas en UTC, ISO 8601, del mismo reloj reemplazable de MDA-2. Crear un ticket pasa a usar el reloj. Los tests de MDA-2 y MDA-3 que comparan horas se ajustan por eso. | Coherencia y tests determinísticos. | Reloj aparte para la creación. | R3, R13 |
| D11 | **Cambio en MDA-1:** `POST /tickets` sin prioridad → 422. Los tests de MDA-1 a MDA-3 pasan a crear tickets con prioridad. | Decisión de negocio del 2026-12-16: la prioridad es obligatoria. | — | R2 |

## C. Lo que el spec no contempla

1. **Tickets anteriores a MDA-4.** Se resuelve con D8. **Revisar con el grupo** si hay bases con datos reales antes de desplegar.
2. **Escritura de `crítica`.** Se resuelve con D1.
3. **Valores aceptados para las horas.** Se resuelve con D5.
4. **Quién modifica los plazos.** No se registra: la autenticación está fuera de alcance. **Requiere consulta humana** cuando se defina la autenticación, porque cualquiera puede cambiar los SLA.

## D. Validación

- **Cobertura de criterios.** Cada `R1` a `R13` tiene al menos un test con nombre `test_rN_...`. Los tests de rechazo comprueban además que no cambió nada.
- **Correspondencia criterio-test.** La tabla de trazabilidad del PR (T7) enlaza cada criterio con sus tests y su implementación.
- **Suite completa.** Se ejecuta pytest completo después de cada tarea, incluidos los 74 tests de MDA-1 a MDA-3, adaptados a la prioridad obligatoria, y debe quedar en verde.
- **Cobertura de código.** Se reporta con pytest-cov. La constitución no fija un mínimo.
- **Seguridad.** Sin secretos en el repositorio.
- **PostgreSQL real.** Queda pendiente probar con `docker compose up` en una máquina con Docker.
