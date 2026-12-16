# Plan de implementación — MDA-6 SLA vencido: marcar y escalar

Estado: propuesta revisable. Sigue [spec.md](spec.md), [constitution.md](../../constitution.md) y el backlog en [backlog.md](../backlog.md). Parte de lo construido en MDA-1 a MDA-5.

## A. Enfoque

MDA-6 extiende la API con los mismos módulos: rutas, schemas, servicio y repositorio en base de datos (PostgreSQL en ejecución, SQLite en tests). Suma dos piezas:

- **La marca de vencido.** Se calcula al consultar, a partir del vencimiento y la respuesta. No se guarda aparte.
- **Un revisor de vencimientos.** Es una tarea de fondo que arranca con la aplicación. Cada N minutos le pide al servicio de tickets que escale los vencidos. Usa el mismo escalamiento de MDA-5, sin usuario.

Rutas:

| Operación | Ruta | Rol | Criterios |
|---|---|---|---|
| Obtener | `GET /tickets/{id}` devuelve `vencido` | Soporte u operaciones | R10 |
| Listar | `GET /tickets` devuelve `vencido`, con los vencidos primero | Soporte u operaciones | R10, R11 |
| Listar solo vencidos | `GET /tickets?vencido=true` | Soporte u operaciones | R12 |

No hay ruta para disparar la revisión: la hace el sistema solo (decisión del 2026-12-16).

Dato nuevo del ticket en las respuestas de la API:

```json
{"id": "…", "…": "…", "vencido": true}
```

El escalamiento automático aparece en `escalamientos` con `"motivo": "SLA vencido"` y `"usuario": null`.

Persistencia: no hay tablas nuevas. La marca se deduce y el escalamiento usa la tabla `escalamientos` de MDA-5.

## B. Decisiones por defecto

Son propuestas revisables, no decisiones definitivas.

| ID | Decisión | Justificación | Alternativa descartada | Criterios cubiertos |
|---|---|---|---|---|
| D1 | La marca se deduce al consultar. Un ticket está vencido si tiene vencimiento y además: no tiene respuesta y la hora actual es posterior al vencimiento, o su respuesta es posterior al vencimiento. No se guarda. | Una sola fuente de verdad, como el nivel (D1 de MDA-5). La marca se ve al instante, sin esperar al revisor. Si la prioridad cambia antes de responder, la marca sigue al vencimiento recalculado (pregunta abierta 2 del spec). | Guardar la marca: habría que mantenerla al día cuando cambia la prioridad. | R1, R2, R3, R10 |
| D2 | Responder justo en la hora del vencimiento cuenta como a tiempo. Vencido es estrictamente después. | "El plazo ya pasó" quiere decir que la hora es posterior. | Vencido desde la hora exacta. | R1, R3 |
| D3 | Un ticket anterior a MDA-4 no tiene vencimiento: nunca está vencido ni escala. | No se inventan fechas (D8 de MDA-4). | — | R1, R4 |
| D4 | Un ticket "ya escaló automáticamente" si su historial tiene algún escalamiento sin usuario. No se guarda aparte. | El historial ya lo dice: en MDA-5 los escalamientos manuales siempre tienen usuario (D8 de MDA-5). | Una columna o tabla de "ya escalado": otra fuente de verdad. | R6 |
| D5 | El revisor es una tarea de fondo que arranca y termina con la aplicación. Revisa una vez al arrancar y después cada `MESA_DE_AYUDA_MINUTOS_REVISION_SLA` minutos, 5 por defecto. Un valor que no sea un entero mayor que cero impide arrancar. | No necesita otro servicio ni un programador externo. Configurable desde el entorno, como los demás parámetros. | Escalar al consultar: si nadie consulta, nunca escala. Cron externo: otro componente para instalar. | R4, R8 |
| D6 | Un error en una revisión se registra en el log y no detiene al revisor. La revisión siguiente lo vuelve a intentar. | Un problema puntual, como la base caída un momento, no debe apagar el escalamiento automático. | Dejar que el error lo detenga. | R8 |
| D7 | Si el escalamiento automático choca con uno manual simultáneo, el sistema lo saltea sin error. La revisión siguiente vuelve a evaluar el ticket. Con varias copias de la aplicación corriendo, la clave (ticket, número de orden) de MDA-5 asegura un solo escalamiento. | Reusa D7 de MDA-5. | Bloquear la tabla durante la revisión. | R4, R6 |
| D8 | Un reloj reemplazable aparte, `reloj_vencimientos`, da la hora actual para la marca y para el revisor. La hora del escalamiento automático es la de la revisión. En los tests es fijo y el test lo mueve a mano, como el de sesiones (D8 de MDA-4b). | Calcular la marca en cada consulta con el reloj de tickets lo haría avanzar y movería las horas de todos los tests anteriores. | Usar el reloj de tickets. | R1, R5 |
| D9 | Listado: primero los vencidos sin respuesta, del vencimiento más antiguo al más reciente; después los demás, en orden de creación. Si dos vencidos tienen el mismo vencimiento, va primero el creado antes. | Lo pidió el negocio. El desempate deja un orden fijo. | — | R11 |
| D10 | Filtro `?vencido=true` para ver solo los vencidos, o `?vencido=false` para ver solo los que no lo están. Respeta el orden de D9. Otro valor → 422. | `false` sale sin costo y completa el filtro. | Solo `true`. | R12 |
| D11 | Motivo fijo del escalamiento automático: `SLA vencido`, definido en el código como constante. | Es parte del comportamiento acordado, no un parámetro de operación. | Configurable. | R5 |

## C. Lo que el spec no contempla

1. **Tickets anteriores a MDA-4.** Se resuelve con D3.
2. **Cambio de prioridad de un ticket vencido.** Se resuelve con D1 y D4: la marca sigue al vencimiento recalculado, y si ya escaló no vuelve a escalar.
3. **Varias copias de la aplicación.** Cada copia corre su revisor. Se resuelve con D7.
4. **Respuesta simultánea con la revisión.** Si alguien responde en el mismo instante en que el revisor escala, el ticket podría quedar escalado con respuesta. La ventana es de milisegundos. Queda como riesgo para revisar.

## D. Validación

- **Cobertura de criterios.** Cada `R1` a `R12` tiene al menos un test con nombre `test_rN_...`.
- **Correspondencia criterio-test.** La tabla de trazabilidad del PR (T7) enlaza cada criterio con sus tests y su implementación.
- **Suite completa.** Se ejecuta pytest completo después de cada tarea, incluidos los 202 tests de MDA-1 a MDA-5, y debe quedar en verde. Los tests que arman la aplicación con el reloj de prueba pasan también `reloj_vencimientos` (D8). Si no, la hora real podría marcar como vencidos sus tickets y cambiar el orden del listado.
- **Revisor.** Se prueba aparte, con un intervalo muy corto y un servicio de prueba, sin esperar 5 minutos.
- **Cobertura de código.** Se reporta con pytest-cov.
- **Seguridad.** Sin secretos en el repositorio.
- **PostgreSQL real.** Queda pendiente probar con `docker compose up` en una máquina con Docker.
