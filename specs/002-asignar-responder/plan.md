# Plan de implementación — MDA-2 Asignar y responder

Estado: propuesta revisable. Sigue [spec.md](spec.md), [constitution.md](../../constitution.md) y el backlog en [backlog.md](../backlog.md). Parte de lo construido en [MDA-1](../001-tickets/plan.md).

## A. Enfoque

MDA-2 extiende la API de MDA-1 con los mismos módulos: rutas, schemas, servicio y repositorio en base de datos (PostgreSQL en ejecución, SQLite en tests). Las reglas de negocio (quién puede ser responsable, cuándo se puede reasignar, responder o editar) viven en el servicio.

Rutas propuestas:

| Operación | Ruta | Criterios |
|---|---|---|
| Asignar o reasignar | `POST /tickets/{id}/asignacion` con `{"responsable": "..."}` | R1 a R6 |
| Responder | `POST /tickets/{id}/respuesta` con `{"contenido": "..."}` | R7 a R11 |
| Editar la respuesta | `PUT /tickets/{id}/respuesta` con `{"contenido": "..."}` | R12 |
| Borrar la respuesta | `DELETE /tickets/{id}/respuesta` no existe: se rechaza | R13 |
| Obtener y listar | `GET /tickets/{id}` y `GET /tickets` devuelven los datos nuevos | R14, R15 |

Datos nuevos del ticket en las respuestas de la API:

```json
{
  "id": "…", "titulo": "…", "descripcion": null,
  "responsable": "ana",
  "asignaciones": [{"responsable": "bruno", "asignado_en": "2026-12-15T13:00:00Z"},
                   {"responsable": "ana",   "asignado_en": "2026-12-15T13:05:00Z"}],
  "respuesta": {"contenido": "…", "respondido_en": "…", "editado_en": null}
}
```

Persistencia: dos tablas nuevas, `asignaciones` y `respuestas`. La tabla `tickets` de MDA-1 no cambia. Por eso la creación automática de tablas (D10 de MDA-1) alcanza también para una base PostgreSQL ya creada, y MDA-2 no necesita migraciones.

## B. Decisiones por defecto

Son propuestas revisables, no decisiones definitivas.

| ID | Decisión | Justificación | Alternativa descartada | Criterios cubiertos |
|---|---|---|---|---|
| D1 | La lista de responsables conocidos entra por la variable de entorno `MESA_DE_AYUDA_RESPONSABLES`, separada por comas (ej. `ana,bruno,carla`). Sin la variable, la lista está vacía y no se puede asignar. | Decisión del 2026-12-11: la lista viene por configuración. La constitución pide configuración por entorno y prohíbe hardcodear reglas de negocio. Solo nombres sintéticos. | Una tabla de responsables con su propia API: es la gestión de la lista, que quedó fuera de alcance. | R1, R6 |
| D2 | El responsable se identifica por el mismo texto que figura en la lista, comparado exacto (mayúsculas incluidas). | Es la regla más simple y predecible. | Comparar sin distinguir mayúsculas. | R1, R6 |
| D3 | Las fechas y horas son UTC, en formato ISO 8601, tomadas del reloj del servidor. El reloj se puede reemplazar en los tests. | UTC evita ambigüedades de zona horaria. Reemplazar el reloj hace que los tests de fechas sean determinísticos. | Hora local del servidor. | R2, R12, R14, R15 |
| D4 | El responsable actual es el de la última asignación. No se guarda aparte. | Una sola fuente de verdad: el historial. | Columna `responsable` en `tickets`, que obligaría a cambiar esa tabla (y a migrar). | R1, R3, R14 |
| D5 | Códigos de rechazo. Ticket inexistente → 404. Datos inválidos (responsable fuera de la lista o faltante, contenido vacío o de solo espacios) → 422. Operación que el estado del ticket no permite (reasignar con respuesta, responder sin responsable, responder dos veces) → 409. Borrar la respuesta → 405. Ningún rechazo modifica el ticket. | 404 y 422 siguen lo hecho en MDA-1. 409 es el código estándar para un conflicto con el estado del recurso. 405 indica que la operación no existe para ese recurso. | Usar 400 para todo. | R4 a R6, R8 a R11, R13 |
| D6 | Asignar y responder devuelven el ticket completo: asignar con 200, responder con 201, editar con 200. | El cliente ve el resultado sin otra consulta, igual que al crear en MDA-1. | Devolver solo un acuse. | R1, R3, R7, R12 |
| D7 | Editar un ticket que todavía no tiene respuesta → 404. | No hay respuesta que editar. El spec no lo define. | 409. | R12 |
| D8 | Asignar al mismo responsable que ya tiene el ticket se acepta y suma una entrada al historial. | Es lo más simple y no pierde información. El spec no lo define. | Rechazarlo con 409. | R3 |
| D9 | `GET /tickets` devuelve los mismos datos nuevos que `GET /tickets/{id}`. | Un solo formato de ticket en toda la API. | Listado resumido sin historial. | R14, R15 |
| D10 | Una sola respuesta por ticket se asegura también en la base: la tabla `respuestas` usa el ID del ticket como clave. Si dos pedidos responden a la vez, el segundo recibe 409. | Evita dos respuestas por una carrera entre pedidos simultáneos. | Controlarlo solo en el servicio. | R9 |

## C. Lo que el spec no contempla

1. **Editar un ticket sin respuesta.** Se resuelve como decisión técnica por defecto (D7). Test: `test_r12_editar_sin_respuesta_devuelve_404`.
2. **Reasignar al mismo responsable.** Se resuelve como decisión técnica por defecto (D8). Test: `test_r3_reasignar_al_mismo_responsable_suma_al_historial`.
3. **Mayúsculas en el nombre del responsable.** Se resuelve como decisión técnica por defecto (D2).
4. **Rechazar la edición tras el cierre.** Pasa a MDA-3, según el spec. En MDA-2 todo ticket está abierto.
5. **Quién asigna, responde o edita.** No se registra: la autenticación está fuera de alcance. **Requiere consulta humana** cuando se defina la autenticación.

## D. Validación

- **Cobertura de criterios.** Cada `R1` a `R15` tiene al menos un test con nombre `test_rN_...`. Los tests de rechazo comprueban además que el ticket no cambió.
- **Correspondencia criterio-test.** La tabla de trazabilidad del PR (T9) enlaza cada criterio con sus tests y su implementación.
- **Suite completa.** Se ejecuta pytest completo después de cada tarea, incluidos los 20 tests de MDA-1, y debe quedar en verde.
- **Cobertura de código.** Se reporta con pytest-cov. La constitución no fija un mínimo.
- **Seguridad.** Solo nombres sintéticos en la lista de responsables. Sin secretos en el repositorio.
- **PostgreSQL real.** Igual que en MDA-1, queda pendiente probar con `docker compose up` en una máquina con Docker.
