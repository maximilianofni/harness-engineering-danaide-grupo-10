# PR — MDA-1 Crear y consultar tickets

**Rama:** `Curso-IA-Agus` → `main`.
**Estado:** los commits T1 a T7 ya están en `origin/main` sin haber pasado por Merge Request (ver "Revisión solicitada"). T8 y T9 están solo en `Curso-IA-Agus`. Pendiente la revisión humana.

## Resumen

Implementa la API de tickets de soporte de MDA-1: crear (R1), obtener por ID (R2), listar (R3), conservar (R4) y separar obtener de listar (R5). Desde T9 los tickets se guardan en base de datos: PostgreSQL en ejecución con Docker Compose y SQLite en tests (D1). Contrato del ticket (D8) confirmado el 2026-12-11.

## Trazabilidad

Historia MDA-1 → Criterio R<n> → Test → Implementación → Commit → PR.

| Criterio | Test | Implementación | Estado |
|---|---|---|---|
| R1 Crear ticket | `test_r1_crea_ticket_y_devuelve_201_con_id`, `test_r1_rechaza_creacion_sin_campos_obligatorios`, `test_r1_rechaza_titulo_vacio`, `test_r1_rechazo_no_persiste_ticket`, `test_r1_rechaza_titulo_de_solo_espacios` | `routes.crear_ticket`, `service.TicketService.create`, `schemas.TicketCreate`, `repository.SqlTicketRepository.add` | Cumplido |
| R2 Obtener ticket | `test_r2_devuelve_ticket_existente`, `test_r2_id_inexistente_devuelve_404`, `test_r2_id_con_formato_invalido_devuelve_404` | `routes.obtener_ticket`, `service.TicketService.get`, `repository.SqlTicketRepository.get` | Cumplido |
| R3 Listar tickets | `test_r3_lista_vacia_devuelve_200_con_lista_vacia`, `test_r3_lista_todos_los_tickets_creados`, `test_r3_lista_tickets_en_orden_de_creacion` | `routes.listar_tickets`, `service.TicketService.list`, `repository.SqlTicketRepository.list` | Cumplido |
| R4 Conservar ticket | `test_r4_ticket_creado_se_puede_consultar_despues`, `test_r4_ticket_creado_aparece_en_listado`, `test_r4_ticket_creado_sigue_disponible_despues_de_reiniciar` | `repository.SqlTicketRepository`, tabla `tickets` | Cumplido, también tras un reinicio (D1) |
| R5 Consultas separadas | `test_r5_obtener_ticket_es_consulta_separada_de_listar`, `test_r5_listar_no_reemplaza_obtener` | Rutas `GET /tickets/{id}` y `GET /tickets` independientes | Cumplido. Tests de caracterización |

## Commits

| Tarea | Commit | Mensaje |
|---|---|---|
| Docs | `ba74ada` | MDA-1: plan de implementación, desglose de tareas y README del encargo |
| T1 | `e7fa41c` | MDA-1 T1: estructura del proyecto, configuración por entorno y pytest |
| T2 | `b3273cb` | MDA-1 T2: R1 crear ticket (parcial) |
| T3 | `d1227df` | MDA-1 T3: R2 obtener ticket por ID |
| T4 | `fd7de83` | MDA-1 T4: R3 listar tickets (cierra T2) |
| T5 | `3b85fba` | MDA-1 T5: R4 conservar ticket (caracterización) |
| T6 | `ff5c64a` | MDA-1 T6: R5 consultas separadas (caracterización) |
| T7 | `d745df1` | MDA-1 T7: trazabilidad y texto del PR |
| Docs | `bd27cb3` | MDA-1: corregir trazabilidad y texto del PR |
| Docs | `270b21e` | MDA-1: D8 confirmada |
| T8 | `1d1d1e7` | MDA-1 T8: R1 rechazar título de solo espacios (D9) |
| T9 | commit `MDA-1 T9` en `Curso-IA-Agus` | MDA-1 T9: R4 persistencia en PostgreSQL (D1, D10) |

## Decisiones técnicas

- **D1** (cambiada en T9, el 2026-12-15) Persistencia en base de datos con SQLAlchemy: PostgreSQL (driver psycopg) en ejecución y SQLite en tests. La URL entra por la variable `DATABASE_URL`. Sin ella se usa una SQLite local (`mesa_de_ayuda.db`, fuera del repositorio). Cumple la constitución.
- **D2** IDs UUID generados por el servidor.
- **D3** `POST /tickets` devuelve 201 con el ticket. Confirmar con Martín.
- **D4** Ticket inexistente o ID con formato inválido → 404. El ID se recibe como texto y se parsea en el servicio, para evitar el 422 por defecto de FastAPI.
- **D5** Listado vacío → 200 con `[]`.
- **D6** Datos inválidos al crear → 422, sin persistir.
- **D7** Orden de creación. Desde T9 lo fija la columna autoincremental `orden` de la tabla `tickets`.
- **D8** `titulo` obligatorio y no vacío; `descripcion` opcional. Confirmada el 2026-12-11.
- **D9** (propuesta, a revisar por el grupo) Un título de solo espacios cuenta como vacío → 422. El título se guarda tal como llega, sin recortar espacios.
- **D10** (propuesta, a revisar por el grupo) Las tablas se crean al arrancar la app si no existen. Todavía no hay migraciones. Cuando una historia cambie una tabla existente (MDA-2 en adelante) habrá que sumar una herramienta de migraciones.

## Desviaciones respecto del plan

- **T2 parcial, cerrada en T4.** El test de no-persistencia de R1 necesita el listado de R3.
- **T5 y T6 sin RED demostrable.** Los tests pasan sin código nuevo, porque el comportamiento ya queda cubierto por T2 a T4. Se commitearon como tests de caracterización, con decisión aprobada.
- **T8 y T9 no estaban en el plan original.** Se agregaron el 2026-12-15 al cerrar las decisiones de la revisión.

## Cambios en el spec

Solo la sección 6 (trazabilidad) de `specs/001-tickets/spec.md`, que decía que no había tests y ahora enlaza los tests de cada `R<n>`. Los criterios no cambiaron. El contrato del ticket (D8) está en `plan.md`, no en el spec.

## Tests ejecutados

- Comando: `pytest` (Python 3.12.10, pytest 9.2.0).
- Resultado: **20 passed**, 0 failed.
- Antes de cada implementación se mostró el RED (T1: `ModuleNotFoundError`; T2, T3 y T4: 404/405 por ruta inexistente; T8: 201 en vez de 422 para un título de solo espacios; T9: 404 al consultar un ticket después de reiniciar).
- Los tests corren sobre SQLite, una base nueva por test (`tests/conftest.py`). **No se probó contra PostgreSQL real**: la máquina de desarrollo no tiene Docker. Solo se verificó que el driver de PostgreSQL carga.

## Cobertura

`pytest --cov=mesa_de_ayuda`: **100%** (98 statements, 0 missed). La constitución no fija un mínimo; el 80% de la consigna no aplica formalmente.

## Cómo levantarlo con PostgreSQL

1. Copiar `.env.example` a `.env` y poner una contraseña propia.
2. `docker compose up --build`.
3. La API queda en `http://localhost:8000` (documentación en `/docs`).

## Calidad y seguridad

- Linter y chequeo de tipos: no ejecutados. La constitución no los define.
- Sin secretos en el repositorio. `.env` está en `.gitignore`; `.env.example` solo tiene valores de ejemplo. Solo se usan datos sintéticos.

## Riesgos pendientes

1. **Sin prueba contra PostgreSQL real.** Falta correr `docker compose up` en una máquina con Docker y crear y consultar un ticket.
2. **Sin migraciones (D10).** MDA-2 va a agregar datos al ticket (responsable, respuesta). Una base PostgreSQL ya creada no se actualiza sola.
3. **Preguntas abiertas del spec (sección 5).** Uso del listado por operaciones (Sofía), campos devueltos por R2 y R3 (Martín), retención (Lucía).

## Revisión solicitada

- Revisar a posteriori los commits `ba74ada` a `d745df1`, que entraron a `main` sin Merge Request. La constitución (sección 5, punto 9) exige revisión humana antes de marcar la fase.
- Probar `docker compose up` con PostgreSQL real.
- Revisar D9 (título de solo espacios → 422) y D10 (tablas sin migraciones), tomadas como propuestas.
