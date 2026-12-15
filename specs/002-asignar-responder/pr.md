# PR — MDA-2 Asignar y responder

**Rama:** `Curso-IA-Agus` → `main`.
**Estado:** listo para revisión humana. Los commits están solo en `Curso-IA-Agus`. No se hizo merge.

## Resumen

Implementa MDA-2 sobre la API de MDA-1: asignar y reasignar un ticket con historial fechado (R1 a R6), responderlo una sola vez y solo si está asignado (R7 a R11), editar la respuesta dejando la hora de la última edición y no poder borrarla (R12, R13), y ver todo al consultar el ticket (R14, R15). Decisiones de negocio del 2026-12-11; decisiones técnicas D1 a D10 en [plan.md](plan.md).

## Trazabilidad

Historia MDA-2 → Criterio R<n> → Test → Implementación → Commit → PR.

| Criterio | Tests | Implementación | Estado |
|---|---|---|---|
| R1 Asignar | `test_r1_asigna_responsable_de_la_lista` | `routes.asignar_ticket`, `service.TicketService.asignar`, `repository.SqlTicketRepository.add_asignacion` | Cumplido |
| R2 Historial con fecha y hora | `test_r2_asignacion_queda_en_historial_con_fecha_y_hora` | Tabla `asignaciones`, reloj inyectado (D3) | Cumplido |
| R3 Reasignar | `test_r3_reasignar_reemplaza_responsable_y_conserva_historial`, `test_r3_reasignar_al_mismo_responsable_suma_al_historial` | Responsable actual = última asignación (D4) | Cumplido. Tests de caracterización |
| R4 No reasignar con respuesta | `test_r4_reasignar_ticket_con_respuesta_devuelve_409_sin_cambios` | `service.TicketService.asignar` | Cumplido |
| R5 Ticket inexistente al asignar | `test_r5_asignar_ticket_inexistente_devuelve_404`, `test_r5_asignar_ticket_con_id_invalido_devuelve_404` | `service.TicketNoEncontrado` | Cumplido |
| R6 Responsable inválido | `test_r6_responsable_fuera_de_la_lista_devuelve_422_sin_cambios`, `test_r6_responsable_con_otras_mayusculas_devuelve_422`, `test_r6_asignar_sin_responsable_devuelve_422_sin_cambios` | `config.Settings.responsables`, `service.DatosInvalidos` | Cumplido |
| R7 Responder | `test_r7_responde_ticket_asignado` | `routes.responder_ticket`, `service.TicketService.responder`, `repository.SqlTicketRepository.add_respuesta` | Cumplido |
| R8 Responder sin responsable | `test_r8_responder_sin_responsable_devuelve_409_sin_cambios` | `service.OperacionNoPermitida` | Cumplido |
| R9 Una sola respuesta | `test_r9_segunda_respuesta_devuelve_409_sin_cambios`, `test_r9_la_base_rechaza_una_segunda_respuesta`, `test_r9_respuestas_simultaneas_devuelven_409` | Control en el servicio y clave de la tabla `respuestas` (D10) | Cumplido |
| R10 Responder ticket inexistente | `test_r10_responder_ticket_inexistente_devuelve_404` | `service.TicketNoEncontrado` | Cumplido |
| R11 Responder sin contenido | `test_r11_responder_sin_contenido_devuelve_422_sin_cambios` | `schemas.RespuestaCreate` | Cumplido |
| R12 Editar la respuesta | `test_r12_editar_reemplaza_contenido_y_registra_hora`, `test_r12_segunda_edicion_reemplaza_la_hora_anterior`, `test_r12_editar_sin_respuesta_devuelve_404`, `test_r12_editar_ticket_inexistente_devuelve_404`, `test_r12_editar_sin_contenido_devuelve_422_sin_cambios` | `routes.editar_respuesta`, `service.TicketService.editar_respuesta`, `repository.SqlTicketRepository.update_respuesta` | Cumplido para tickets abiertos. El rechazo tras el cierre va en MDA-3 |
| R13 No borrar la respuesta | `test_r13_borrar_respuesta_devuelve_405_y_no_la_borra` | La ruta no acepta `DELETE` | Cumplido. Test de caracterización |
| R14 Consultar responsable e historial | `test_r14_ticket_nuevo_no_tiene_responsable_ni_historial`, `test_r14_obtener_devuelve_responsable_e_historial` | `schemas.Ticket`, `repository.SqlTicketRepository._completar` | Cumplido |
| R15 Consultar respuesta y edición | `test_r15_ticket_nuevo_no_tiene_respuesta`, `test_r15_obtener_devuelve_la_respuesta`, `test_r15_obtener_devuelve_la_hora_de_la_ultima_edicion` | `schemas.Respuesta`, `repository.SqlTicketRepository._completar` | Cumplido |

Tests de base, sin criterio: `test_config_lee_la_lista_de_responsables_del_entorno`, `test_config_sin_responsables_devuelve_lista_vacia`, `test_reloj_por_defecto_da_la_hora_en_utc`.

## Commits

| Tarea | Commit | Mensaje |
|---|---|---|
| Spec | `3fe98d6`, `8e24ac2` | MDA-2: spec de asignar y responder; decisiones del 2026-12-11 |
| Plan | `104602a` | MDA-2: plan de implementación y desglose de tareas |
| T1 | `8ae9482` | MDA-2 T1: base de responsables, reloj y formato del ticket |
| T2 | `f26d1e1` | MDA-2 T2: R1, R2 y R14 asignar un ticket |
| T3 | `e8a114e` | MDA-2 T3: R3 reasignar conservando el historial (caracterización) |
| T4 | `aaccc74` | MDA-2 T4: R5 y R6 rechazos de la asignación |
| T5 | `1bf4bc8` | MDA-2 T5: R7, R8, R10, R11 y R15 responder un ticket |
| T6 | `5daba32` | MDA-2 T6: R9 y R4 una sola respuesta y sin reasignar después |
| T7 | `8835685` | MDA-2 T7: R12 y R15 editar la respuesta con constancia |
| T8 | `93a7cb5` | MDA-2 T8: R13 no se puede borrar la respuesta (caracterización) |
| T9 | commit `MDA-2 T9` en `Curso-IA-Agus` | MDA-2 T9: trazabilidad, cobertura y texto del PR |

## API nueva

| Operación | Ruta | Éxito | Rechazos |
|---|---|---|---|
| Asignar o reasignar | `POST /tickets/{id}/asignacion` `{"responsable": "ana"}` | 200 | 404 ticket inexistente; 422 responsable fuera de la lista; 409 ticket con respuesta |
| Responder | `POST /tickets/{id}/respuesta` `{"contenido": "…"}` | 201 | 404; 422 sin contenido; 409 sin responsable o ya respondido |
| Editar la respuesta | `PUT /tickets/{id}/respuesta` `{"contenido": "…"}` | 200 | 404 ticket inexistente o sin respuesta; 422 sin contenido |
| Borrar la respuesta | `DELETE /tickets/{id}/respuesta` | — | 405 siempre |

`GET /tickets/{id}` y `GET /tickets` suman `responsable`, `asignaciones` y `respuesta`.

## Desviaciones respecto del plan

- **T3 y T8 sin RED demostrable.** Pasan sin código nuevo: T3 por cómo T2 guarda el historial, T8 porque FastAPI responde 405 a un método que la ruta no tiene. Se commitearon como tests de caracterización. T8 ya lo preveía el plan.
- **`test_r10_responder_ticket_inexistente_devuelve_404` pasó antes de T5**, porque la ruta no existía y respondía 404 por eso. Desde T5 da 404 porque el ticket no existe.
- **Tests agregados** a los del plan: ID inválido (R5), mayúsculas (R6, D2), respuestas simultáneas (R9, D10), editar ticket inexistente (R12) y reloj UTC (base).
- **Lista de responsables en Docker.** Se sumó `MESA_DE_AYUDA_RESPONSABLES` a `.env.example` y a `docker-compose.yml`.

## Cambios en el spec

Solo la sección 6 (trazabilidad) de `spec.md`, que ahora enlaza los tests. Los criterios no cambiaron.

## Tests ejecutados

- Comando: `pytest` (Python 3.12.10, pytest 9.2.0).
- Resultado: **51 passed**, 0 failed. Incluye los 20 tests de MDA-1, que siguen en verde.
- Los tests corren sobre SQLite. **No se probó contra PostgreSQL real**: la máquina de desarrollo no tiene Docker.

## Cobertura

`pytest --cov=mesa_de_ayuda`: **100%** (234 statements, 0 missed).

## Calidad y seguridad

- Linter y chequeo de tipos: no ejecutados. La constitución no los define.
- Sin secretos en el repositorio. Los responsables de ejemplo (`ana`, `bruno`, `carla`) son sintéticos.

## Riesgos pendientes

1. **Sin prueba contra PostgreSQL real.** En especial las horas con zona horaria y la clave única de `respuestas`.
2. **R12 tras el cierre.** Hasta MDA-3 no hay tickets cerrados; el rechazo de la edición de un ticket cerrado se especifica y prueba en MDA-3.
3. **Quién asigna, responde o edita no se registra** (plan, sección C.5). Depende de que se defina la autenticación.
4. **Sin lista de responsables configurada no se puede asignar.** Hay que definir `MESA_DE_AYUDA_RESPONSABLES` al desplegar.

## Revisión solicitada

- Revisar las decisiones técnicas D1 a D10 del [plan](plan.md), tomadas como propuestas.
- Probar `docker compose up` con PostgreSQL real: asignar, responder y editar un ticket.
- Revisar MDA-1 antes, porque MDA-2 depende de ella y su casilla del backlog sigue abierta.
