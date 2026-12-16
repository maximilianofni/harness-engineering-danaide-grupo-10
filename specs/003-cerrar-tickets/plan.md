# Plan de implementación — MDA-3 Cerrar tickets

Estado: propuesta revisable. Sigue [spec.md](spec.md), [constitution.md](../../constitution.md) y el backlog en [backlog.md](../backlog.md). Parte de lo construido en [MDA-1](../001-tickets/plan.md) y [MDA-2](../002-asignar-responder/plan.md).

## A. Enfoque

MDA-3 extiende la API con los mismos módulos: rutas, schemas, servicio y repositorio en base de datos (PostgreSQL en ejecución, SQLite en tests). Las reglas de negocio viven en el servicio: cuándo se puede cerrar, qué motivos valen y qué ya no se puede hacer con un ticket cerrado.

Rutas propuestas:

| Operación | Ruta | Criterios |
|---|---|---|
| Cerrar | `POST /tickets/{id}/cierre` con `{"motivo": "...", "comentario": "..."}` | R1 a R6 |
| Editar la respuesta de un ticket cerrado | `PUT /tickets/{id}/respuesta` existente: se rechaza | R7 |
| Reabrir | `DELETE /tickets/{id}/cierre` no existe: se rechaza | R8 |
| Obtener y listar | `GET /tickets/{id}` y `GET /tickets` devuelven los datos nuevos | R9 |

Datos nuevos del ticket en las respuestas de la API:

```json
{
  "id": "…", "titulo": "…", "descripcion": null,
  "responsable": "ana", "asignaciones": […], "respuesta": {…},
  "estado": "cerrado",
  "cierre": {"motivo": "resuelto", "comentario": null, "cerrado_en": "2026-12-16T13:10:00Z"}
}
```

Un ticket abierto devuelve `"estado": "abierto"` y `"cierre": null`.

Persistencia: una tabla nueva, `cierres`. Las tablas de MDA-1 y MDA-2 no cambian. Por eso la creación automática de tablas (D10 de MDA-1) alcanza también para una base ya creada, y MDA-3 no necesita migraciones.

## B. Decisiones por defecto

Son propuestas revisables, no decisiones definitivas.

| ID | Decisión | Justificación | Alternativa descartada | Criterios cubiertos |
|---|---|---|---|---|
| D1 | La lista de motivos de cierre entra por la variable de entorno `MESA_DE_AYUDA_MOTIVOS_CIERRE`, separada por comas. Ejemplo en `.env.example` y `docker-compose.yml`: `resuelto,duplicado,no reproducible,sin respuesta del solicitante,fuera de alcance`. Sin la variable, la lista está vacía y no se puede cerrar. | Decisión del 2026-12-16: la lista viene por configuración. Mismo mecanismo que los responsables (D1 de MDA-2). | Una tabla de motivos con su propia API: es la gestión de la lista, que quedó fuera de alcance. | R1, R6 |
| D2 | El motivo se compara exacto con la lista, mayúsculas incluidas. | Igual que los responsables (D2 de MDA-2). Valores exactos dan métricas limpias. | Comparar sin distinguir mayúsculas. | R1, R6 |
| D3 | El comentario es opcional. Si falta, está vacío o es de solo espacios, se guarda como `null`. Admite hasta 2000 caracteres; más largo → 422. | Un comentario en blanco no aporta información. El límite evita textos desmedidos. | Rechazar el comentario en blanco con 422: obliga al cliente a no mandarlo, sin beneficio. | R1, R9 |
| D4 | El estado del ticket se deduce: está cerrado si tiene un cierre registrado. No se guarda aparte. | Una sola fuente de verdad, como el responsable actual (D4 de MDA-2). | Columna `estado` en `tickets`, que obligaría a migrar. | R1, R9 |
| D5 | Códigos de rechazo. Ticket inexistente → 404. Motivo faltante o fuera de la lista, comentario demasiado largo → 422. Cerrar sin respuesta, cerrar dos veces o editar la respuesta de un ticket cerrado → 409. Reabrir → 405. Ningún rechazo modifica el ticket. | Mismo criterio que MDA-2 (D5): 422 datos inválidos, 409 conflicto con el estado, 405 operación inexistente. | Usar 400 para todo. | R3 a R8 |
| D6 | Orden de los controles al cerrar: primero que el ticket exista, después los datos (motivo), después el estado (ya cerrado, sin respuesta). | Mismo orden que al asignar en MDA-2. | Controlar el estado antes que los datos. | R3 a R6 |
| D7 | Cerrar devuelve el ticket completo con 200. | El cliente ve el resultado sin otra consulta, igual que asignar. | Devolver solo un acuse. | R1 |
| D8 | Un solo cierre por ticket se asegura también en la base: la tabla `cierres` usa el ID del ticket como clave. Si dos pedidos cierran a la vez, el segundo recibe 409. | Evita dos cierres por una carrera entre pedidos simultáneos. Igual que D10 de MDA-2. | Controlarlo solo en el servicio. | R4 |
| D9 | Las fechas y horas son UTC en ISO 8601, del mismo reloj reemplazable de MDA-2. | Coherencia con MDA-2 y tests determinísticos. | Hora local. | R2, R9 |

## C. Lo que el spec no contempla

1. **Comentario en blanco o muy largo.** Se resuelve como decisión técnica por defecto (D3).
2. **Mayúsculas en el motivo.** Se resuelve como decisión técnica por defecto (D2).
3. **Qué rechazo gana si hay varios problemas a la vez.** Se resuelve con D6.
4. **Nombres definitivos de los motivos.** **Requiere consulta al grupo.** No cambia el código: se configura.
5. **Quién cierra.** No se registra: la autenticación está fuera de alcance. Queda junto con la auditoría como pendiente para el grupo.

## D. Validación

- **Cobertura de criterios.** Cada `R1` a `R9` tiene al menos un test con nombre `test_rN_...`. Los tests de rechazo comprueban además que el ticket no cambió.
- **Reglas de MDA-2 sobre un ticket cerrado.** Tests que confirman que no se puede reasignar (MDA-2 R4) ni volver a responder (MDA-2 R9) un ticket cerrado.
- **Correspondencia criterio-test.** La tabla de trazabilidad del PR (T7) enlaza cada criterio con sus tests y su implementación.
- **Suite completa.** Se ejecuta pytest completo después de cada tarea, incluidos los 51 tests de MDA-1 y MDA-2, y debe quedar en verde.
- **Cobertura de código.** Se reporta con pytest-cov. La constitución no fija un mínimo.
- **Seguridad.** Sin datos reales en los ejemplos. Sin secretos en el repositorio.
- **PostgreSQL real.** Igual que en MDA-1 y MDA-2, queda pendiente probar con `docker compose up` en una máquina con Docker.
