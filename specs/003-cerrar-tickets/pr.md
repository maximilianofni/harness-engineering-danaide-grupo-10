# PR — MDA-3 Cerrar tickets

**Rama:** `Curso-IA-Agus` → `main`.
**Estado:** listo para revisión humana. Los commits están solo en `Curso-IA-Agus`. No se hizo merge.

## Resumen

Implementa MDA-3 sobre MDA-1 y MDA-2:
- cerrar un ticket respondido con un motivo de una lista fija, un comentario opcional y la fecha y hora del cierre (R1, R2);
- rechazar el cierre sin respuesta, dos veces, de un ticket inexistente o con un motivo inválido (R3 a R6);
- después del cierre, no editar la respuesta ni reabrir el ticket (R7, R8);
- ver el estado y el cierre al consultar el ticket (R9).

Decisiones de negocio del 2026-12-15 y 2026-12-16. Decisiones técnicas D1 a D9 en [plan.md](plan.md).

## Trazabilidad

Historia MDA-3 → Criterio R<n> → Test → Implementación → Commit → PR.

| Criterio | Tests | Implementación | Estado |
|---|---|---|---|
| R1 Cerrar con motivo y comentario | `test_r1_cierra_ticket_respondido_con_motivo_de_la_lista`, `test_r1_cierre_guarda_el_comentario`, `test_r1_comentario_en_blanco_se_guarda_como_null`, `test_r1_comentario_demasiado_largo_devuelve_422_sin_cambios`, `test_r1_comentario_de_2000_caracteres_se_acepta` | `routes.cerrar_ticket`, `schemas.CierreCreate`, `service.TicketService.cerrar`, `repository.SqlTicketRepository.add_cierre` | Cumplido |
| R2 Fecha y hora del cierre | `test_r2_cierre_registra_fecha_y_hora` | Tabla `cierres`, reloj inyectado (D9) | Cumplido |
| R3 Cerrar sin respuesta | `test_r3_cerrar_sin_respuesta_devuelve_409_sin_cambios` | `service.OperacionNoPermitida` | Cumplido |
| R4 Cerrar dos veces | `test_r4_cerrar_ticket_cerrado_devuelve_409_sin_cambios`, `test_r4_cierres_simultaneos_devuelven_409` | Control en el servicio y clave de la tabla `cierres` (D8) | Cumplido |
| R5 Cerrar ticket inexistente | `test_r5_cerrar_ticket_inexistente_devuelve_404` | `service.TicketNoEncontrado` | Cumplido |
| R6 Motivo faltante o fuera de la lista | `test_r6_cerrar_sin_motivo_devuelve_422_sin_cambios`, `test_r6_motivo_fuera_de_la_lista_devuelve_422_sin_cambios`, `test_r6_motivo_con_otras_mayusculas_devuelve_422`, `test_r6_motivo_invalido_gana_sobre_ticket_sin_respuesta` | `config.Settings.motivos_cierre`, `service.DatosInvalidos` | Cumplido |
| R7 No editar la respuesta de un ticket cerrado | `test_r7_editar_respuesta_de_ticket_cerrado_devuelve_409_sin_cambios`, `test_r7_se_puede_editar_antes_de_cerrar` | `service.TicketService.editar_respuesta` | Cumplido |
| R8 No reabrir | `test_r8_reabrir_devuelve_405_y_sigue_cerrado` | La ruta de cierre no acepta `DELETE` | Cumplido. Test de caracterización |
| R9 Consultar estado y cierre | `test_r9_ticket_nuevo_esta_abierto_y_sin_cierre`, `test_r9_obtener_devuelve_estado_y_cierre` | `schemas.Ticket`, `schemas.Cierre`, `repository.SqlTicketRepository._completar`, estado deducido (D4) | Cumplido |

Reglas de MDA-2 confirmadas sobre un ticket cerrado (tests de caracterización): `test_ticket_cerrado_no_se_puede_reasignar` (MDA-2 R4) y `test_ticket_cerrado_no_se_puede_volver_a_responder` (MDA-2 R9).

Tests de base, sin criterio: `test_config_lee_la_lista_de_motivos_del_entorno` y `test_config_sin_motivos_devuelve_lista_vacia`.

## Commits

| Tarea | Commit | Mensaje |
|---|---|---|
| Spec | `c425097`, `a573d8f` | MDA-3: spec Cerrar tickets; motivo de cierre de lista fija y comentario opcional |
| Plan | `5854efc` | MDA-3: plan y tareas |
| T1 | `9c7e5cf` | MDA-3 T1: lista de motivos de cierre y estado del ticket |
| T2 | `0f4a263` | MDA-3 T2: R1, R2 y R9 cerrar un ticket |
| T3 | `2690cd5` | MDA-3 T3: R3, R5 y R6 rechazos del cierre |
| T4 | `388697b` | MDA-3 T4: R4 no se cierra dos veces |
| T5 | `4befb97` | MDA-3 T5: R7 no se edita la respuesta de un ticket cerrado |
| T6 | `1cc2766` | MDA-3 T6: R8 no se reabre y reglas de MDA-2 sobre un ticket cerrado (caracterización) |
| T7 | commit `MDA-3 T7` en `Curso-IA-Agus` | MDA-3 T7: trazabilidad, cobertura y texto del PR |

## API nueva

| Operación | Ruta | Éxito | Rechazos |
|---|---|---|---|
| Cerrar | `POST /tickets/{id}/cierre` `{"motivo": "resuelto", "comentario": "…"}` | 200 | 404 ticket inexistente; 422 motivo faltante o fuera de la lista, comentario de más de 2000 caracteres; 409 sin respuesta o ya cerrado |
| Reabrir | `DELETE /tickets/{id}/cierre` | — | 405 siempre |
| Editar la respuesta | `PUT /tickets/{id}/respuesta` (de MDA-2) | 200 | Suma 409 si el ticket está cerrado |

`GET /tickets/{id}` y `GET /tickets` suman `estado` (`"abierto"` o `"cerrado"`) y `cierre` (`motivo`, `comentario`, `cerrado_en`, o `null`).

## Desviaciones respecto del plan

- **T6 sin RED demostrable.** Pasa sin código nuevo, como lo preveía el plan. Se commiteó como tests de caracterización.
- **Algunos tests pasaron antes de su tarea:**
  - en T3, ticket inexistente, falta de motivo y comentario de 2000 caracteres ya pasaban desde T2;
  - en T5, editar antes de cerrar ya funcionaba desde MDA-2.
- **Tests agregados** a los del plan: `test_r6_motivo_invalido_gana_sobre_ticket_sin_respuesta` (D6) y `test_r1_comentario_de_2000_caracteres_se_acepta` (límite de D3).
- **Fixture de tests.** `cliente` configura los motivos sintéticos `resuelto`, `duplicado` y `fuera de alcance`.

## Cambios en otros specs

- Sección 6 (trazabilidad) del [spec de MDA-3](spec.md), que ahora enlaza los tests.
- En el [PR de MDA-2](../002-asignar-responder/pr.md) se marcó como resuelto en MDA-3 el pendiente de editar la respuesta tras el cierre.

Los criterios no cambiaron.

## Tests ejecutados

- Comando: `pytest` (Python 3.12.10).
- Resultado: **74 passed**, 0 failed. Incluye los 51 tests de MDA-1 y MDA-2, que siguen en verde.
- Advertencia: la advertencia de deprecación de `httpx` en el `TestClient` de Starlette ya estaba antes de MDA-3.
- Los tests corren sobre SQLite. **No se probó contra PostgreSQL real**: la máquina de desarrollo no tiene Docker.

## Cobertura

`pytest --cov=mesa_de_ayuda`: **100%** (284 statements, 0 missed).

## Calidad y seguridad

- Linter y chequeo de tipos: no ejecutados. La constitución no los define.
- Sin secretos en el repositorio. Los motivos y responsables de ejemplo son sintéticos.

## Riesgos pendientes

1. **Sin prueba contra PostgreSQL real.** En especial la clave única de `cierres` y las horas con zona horaria.
2. **Nombres de los motivos sin validar.** La lista de `.env.example` es un ejemplo. El grupo debe definirla antes de desplegar.
3. **Sin lista de motivos configurada no se puede cerrar.** Hay que definir `MESA_DE_AYUDA_MOTIVOS_CIERRE` al desplegar.
4. **Quién cierra no se registra.** La auditoría completa queda pendiente, como historia aparte, hasta que se defina la autenticación.

## Revisión solicitada

- Revisar las decisiones técnicas D1 a D9 del [plan](plan.md), tomadas como propuestas.
- Validar la lista de motivos de cierre.
- Probar `docker compose up` con PostgreSQL real: cerrar un ticket y consultar el cierre.
- Revisar MDA-1 y MDA-2 antes, porque MDA-3 depende de ellas y sus casillas del backlog siguen abiertas.
