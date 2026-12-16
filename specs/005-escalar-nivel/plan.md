# Plan de implementación — MDA-5 Escalar de nivel

Estado: propuesta revisable. Sigue [spec.md](spec.md), [constitution.md](../../constitution.md) y el backlog en [backlog.md](../backlog.md). Parte de lo construido en MDA-1 a MDA-4b.

## A. Enfoque

MDA-5 extiende la API con los mismos módulos: rutas, schemas, servicio y repositorio en base de datos (PostgreSQL en ejecución, SQLite en tests). Las reglas de negocio viven en el servicio de tickets: cuándo se puede escalar y a qué nivel. El usuario que escala sale de la sesión de MDA-4b.

Rutas propuestas:

| Operación | Ruta | Rol | Criterios |
|---|---|---|---|
| Cambiar de nivel | `POST /tickets/{id}/escalamiento` con `{"nivel": 2, "motivo": "..."}` | Soporte u operaciones | R2 a R8 |
| Obtener y listar | `GET /tickets/{id}` y `GET /tickets` devuelven los datos nuevos | Soporte u operaciones | R1, R9 |

Datos nuevos del ticket en las respuestas de la API:

```json
{
  "id": "…", "…": "…",
  "nivel": 2,
  "escalamientos": [
    {"nivel_anterior": 1, "nivel_nuevo": 2, "motivo": "Requiere acceso al servidor",
     "escalado_en": "2026-12-16T13:05:00Z", "usuario": "martin"}
  ]
}
```

Persistencia: una tabla nueva, `escalamientos`. Las tablas anteriores no cambian, así que no hacen falta migraciones.

## B. Decisiones por defecto

Son propuestas revisables, no decisiones definitivas.

| ID | Decisión | Justificación | Alternativa descartada | Criterios cubiertos |
|---|---|---|---|---|
| D1 | El nivel actual se deduce: es el nivel nuevo del último escalamiento o, si no hay, 1. No se guarda aparte. | Una sola fuente de verdad, como el responsable (D4 de MDA-2). Los tickets anteriores a MDA-5 quedan en nivel 1 sin tocar datos. | Columna `nivel` en `tickets`: obligaría a migrar. | R1, R2, R9 |
| D2 | La solicitud indica el nivel de destino, no "subir" o "bajar". | El cliente dice a dónde va el ticket. Si dos personas escalan a la vez desde el mismo nivel, la segunda recibe un rechazo en lugar de subir dos niveles sin querer. | `{"accion": "subir"}`: dos pedidos simultáneos saltarían un nivel. | R2, R4 |
| D3 | El nivel es un entero 1, 2 o 3, como número JSON. Otro valor o texto (`"2"`) → 422. Un nivel válido que no es el inmediato superior ni el inferior, incluido el mismo nivel actual → 409, porque depende del estado del ticket. | 422 para datos inválidos y 409 para conflictos con el estado, como en MDA-2 a MDA-4. | 422 para todo. | R4 |
| D4 | El motivo es obligatorio, no puede estar vacío ni ser solo espacios, y admite hasta 2000 caracteres. Si no cumple → 422. | Igual que el comentario de cierre de MDA-3, pero obligatorio. | Sin límite de largo. | R2, R7 |
| D5 | Códigos de rechazo. Ticket inexistente → 404. Datos inválidos → 422. Ticket con respuesta o nivel no contiguo → 409. Orden de controles: existencia, datos, respuesta, nivel. Ningún rechazo modifica el ticket. | Mismo criterio y orden que en MDA-3 y MDA-4. | — | R4 a R7 |
| D6 | Cambiar de nivel devuelve el ticket completo con 200. | El cliente ve el resultado sin otra consulta. | Devolver solo un acuse. | R2 |
| D7 | Cada escalamiento guarda un número de orden dentro del ticket, único por ticket en la base. Si dos pedidos escalan a la vez, el segundo recibe 409. | Evita dos escalamientos desde el mismo nivel por una carrera, como D10 de MDA-2. | Controlarlo solo en el servicio. | R2, R4 |
| D8 | El usuario del escalamiento es el de la sesión. En la base admite `null`, reservado para el escalamiento automático de MDA-6, que no tiene usuario. En MDA-5 nunca queda en `null`. | MDA-6 no necesitará cambiar la tabla. | Exigirlo siempre: MDA-6 tendría que inventar un usuario. | R3 |
| D9 | La fecha y hora del escalamiento sale del mismo reloj reemplazable de los tickets. | Coherencia y tests determinísticos. | Reloj aparte. | R3 |

## C. Lo que el spec no contempla

1. **Tickets anteriores a MDA-5.** Se resuelve con D1: quedan en nivel 1.
2. **"Escalar" al mismo nivel.** Se resuelve con D3: 409.
3. **Escalamientos simultáneos.** Se resuelve con D2 y D7.
4. **Escalamiento automático sin usuario.** Se deja preparado con D8 para MDA-6.

## D. Validación

- **Cobertura de criterios.** Cada `R1` a `R9` tiene al menos un test con nombre `test_rN_...`. Los tests de rechazo comprueban además que el ticket no cambió.
- **Correspondencia criterio-test.** La tabla de trazabilidad del PR (T6) enlaza cada criterio con sus tests y su implementación.
- **Suite completa.** Se ejecuta pytest completo después de cada tarea, incluidos los 171 tests de MDA-1 a MDA-4b, y debe quedar en verde. El recorrido de rutas de MDA-4b comprueba que la ruta nueva pide sesión.
- **Cobertura de código.** Se reporta con pytest-cov.
- **Seguridad.** Sin secretos en el repositorio.
- **PostgreSQL real.** Queda pendiente probar con `docker compose up` en una máquina con Docker.
