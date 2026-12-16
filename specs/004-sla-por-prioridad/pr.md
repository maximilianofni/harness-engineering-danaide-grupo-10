# PR — MDA-4 SLA por prioridad

**Rama:** `Curso-IA-Agus` → `main`.
**Estado:** listo para revisión humana. Los commits están solo en `Curso-IA-Agus`. No se hizo merge.

## Resumen

Implementa MDA-4 sobre MDA-1 a MDA-3:
- cada ticket se crea con una prioridad obligatoria (`critica`, `alta`, `media` o `baja`) y guarda su fecha y hora de creación y su vencimiento, que es la creación más el plazo de la prioridad en horas corridas (R1 a R3);
- la prioridad se puede cambiar mientras el ticket no tenga respuesta, y el vencimiento se recalcula desde la creación (R4 a R7);
- los plazos vienen por defecto (4, 8, 24 y 72 h) y se consultan y modifican en `/configuracion/plazos`, sin alterar los tickets existentes (R8 a R12);
- al consultar un ticket se ven la prioridad, la creación y el vencimiento (R13).

Decisiones de negocio del 2026-12-16. Decisiones técnicas D1 a D11 en [plan.md](plan.md).

## Trazabilidad

Historia MDA-4 → Criterio R<n> → Test → Implementación → Commit → PR.

| Criterio | Tests | Implementación | Estado |
|---|---|---|---|
| R1 Crear con prioridad | `test_r1_crea_ticket_con_prioridad` | `schemas.TicketCreate`, `service.TicketService.create`, `repository.SqlTicketRepository.add` | Cumplido |
| R2 Prioridad obligatoria | `test_r2_crear_sin_prioridad_devuelve_422_y_no_crea`, `test_r2_prioridad_fuera_de_la_lista_devuelve_422_y_no_crea`, `test_r2_prioridad_con_tilde_o_mayusculas_devuelve_422` | `schemas.Prioridad`, `schemas.TicketCreate` | Cumplido. Tests de caracterización |
| R3 Creación y vencimiento | `test_r3_vencimiento_es_creacion_mas_plazo`, `test_r3_cada_prioridad_usa_su_plazo` | `service.TicketService._vencimiento`, tabla `slas` (D4, D9) | Cumplido |
| R4 Cambiar la prioridad | `test_r4_cambiar_prioridad_recalcula_vencimiento_desde_la_creacion`, `test_r4_cambiar_prioridad_de_ticket_asignado_sin_respuesta` | `routes.cambiar_prioridad`, `service.TicketService.cambiar_prioridad`, `repository.SqlTicketRepository.update_prioridad` | Cumplido |
| R5 No cambiar con respuesta | `test_r5_cambiar_prioridad_de_ticket_respondido_devuelve_409_sin_cambios`, `test_r5_cambiar_prioridad_de_ticket_cerrado_devuelve_409` | `service.OperacionNoPermitida` | Cumplido |
| R6 Ticket inexistente | `test_r6_cambiar_prioridad_de_ticket_inexistente_devuelve_404` | `service.TicketNoEncontrado` | Cumplido |
| R7 Prioridad inválida al cambiar | `test_r7_cambiar_sin_prioridad_devuelve_422_sin_cambios`, `test_r7_cambiar_a_prioridad_fuera_de_la_lista_devuelve_422_sin_cambios` | `schemas.PrioridadUpdate` | Cumplido |
| R8 Plazos por defecto | `test_r8_plazos_por_defecto`, `test_config_sin_plazos_usa_los_del_spec` | `config.PLAZOS_DEL_SPEC`, `config._leer_plazos` (D2) | Cumplido |
| R9 Consultar plazos | `test_r9_consultar_plazos_devuelve_cada_prioridad` | `routes.consultar_plazos`, `service.TicketService.plazos` | Cumplido |
| R10 Modificar un plazo | `test_r10_modificar_plazo_cambia_el_plazo_vigente`, `test_r10_plazo_modificado_se_usa_al_crear`, `test_r10_plazo_modificado_se_usa_al_cambiar_prioridad`, `test_r10_plazo_modificado_sobrevive_al_reinicio`, `test_r10_modificar_dos_veces_deja_el_ultimo` | `routes.modificar_plazo`, `service.TicketService.modificar_plazo`, `repository.SqlTicketRepository.set_plazo`, tabla `plazos` (D3) | Cumplido |
| R11 Plazo inválido | `test_r11_prioridad_fuera_de_la_lista_devuelve_422_sin_cambios`, `test_r11_horas_invalidas_devuelven_422_sin_cambios` (0, -1, 2.5, "6", null, true) | `schemas.PlazoUpdate` (D5) | Cumplido |
| R12 Vencimientos existentes no cambian | `test_r12_modificar_plazo_no_cambia_vencimientos_existentes` | Vencimiento guardado en `slas` (D4) | Cumplido |
| R13 Consultar prioridad y vencimiento | `test_r13_obtener_devuelve_prioridad_creacion_y_vencimiento` | `schemas.Ticket`, `repository.SqlTicketRepository._completar` | Cumplido |

Otros tests:
- Base, sin criterio: `test_config_lee_los_plazos_del_entorno` y `test_config_rechaza_plazos_invalidos`.
- Tickets anteriores a MDA-4 (D8): `test_ticket_anterior_a_mda4_devuelve_nulos_y_no_cambia_prioridad`.

## Commits

| Tarea | Commit | Mensaje |
|---|---|---|
| Spec | `60c9e60` | MDA-4: spec SLA por prioridad |
| Plan | `224a9d5` | MDA-4: decisiones confirmadas, plan y tareas |
| T1 | `3a45c18` | MDA-4 T1: plazos por defecto y consulta de plazos |
| T2 | `ea0f931` | MDA-4 T2: R1, R3 y R13 crear con prioridad y vencimiento |
| T3 | `d00bd25` | MDA-4 T3: R2 prioridad obligatoria al crear (caracterización) |
| T4 | `1262cfb` | MDA-4 T4: R4, R6 y R7 cambiar la prioridad |
| T5 | `e743b69` | MDA-4 T5: R5 no cambiar la prioridad después de responder |
| T6 | `58488b0` | MDA-4 T6: R10, R11 y R12 modificar un plazo |
| T7 | commit `MDA-4 T7` en `Curso-IA-Agus` | MDA-4 T7: trazabilidad, cobertura y texto del PR |

## API nueva o modificada

| Operación | Ruta | Éxito | Rechazos |
|---|---|---|---|
| Crear (modificada) | `POST /tickets` `{"titulo": "…", "prioridad": "alta"}` | 201 | Suma 422 sin prioridad o con una prioridad fuera de la lista |
| Cambiar la prioridad | `PUT /tickets/{id}/prioridad` `{"prioridad": "critica"}` | 200 | 404 ticket inexistente; 422 prioridad inválida; 409 ticket con respuesta o anterior a MDA-4 |
| Consultar los plazos | `GET /configuracion/plazos` | 200 | — |
| Modificar un plazo | `PUT /configuracion/plazos/{prioridad}` `{"horas": 6}` | 200 | 422 prioridad fuera de la lista u horas que no son un entero mayor que cero |

`GET /tickets/{id}` y `GET /tickets` suman `prioridad`, `creado_en` y `vence_en`.

## Cambios que afectan historias anteriores

- **Crear un ticket sin prioridad ahora se rechaza** (decisión del 2026-12-16). Lo anoté en el [spec de MDA-1](../001-tickets/spec.md), sección 4.
- **Se adaptaron 12 archivos de tests de MDA-1 a MDA-3:**
  - crean tickets con `"prioridad": "media"`;
  - en MDA-2 y MDA-3, las horas esperadas se corrieron un minuto, porque crear un ticket ahora usa el reloj (D10).
  Ninguna regla anterior cambió.

## Desviaciones respecto del plan

- **T3 sin RED demostrable.** Pasa sin código nuevo, como lo preveía el plan: desde T2 el schema exige la prioridad. Se commiteó como tests de caracterización.
- **Algunos tests pasaron antes de su tarea:**
  - en T4, ticket inexistente daba 404 porque la ruta no existía;
  - en T6, `test_r12_…` pasaba porque todavía no se podía modificar un plazo.
- **Tests agregados** a los del plan:
  - plazos mal escritos en la variable de entorno: la API no arranca;
  - modificar un plazo dos veces;
  - `null` y `true` como horas.

## Tests ejecutados

- Comando: `pytest` (Python 3.12.10).
- Resultado: **117 passed**, 0 failed. Incluye los 74 tests de MDA-1 a MDA-3, adaptados.
- Advertencia: la advertencia de deprecación de `httpx` en el `TestClient` de Starlette ya estaba antes.
- Los tests corren sobre SQLite. **No se probó contra PostgreSQL real**: la máquina de desarrollo no tiene Docker.

## Cobertura

`pytest --cov=mesa_de_ayuda`: **100%** (349 statements, 0 missed).

## Calidad y seguridad

- Linter y chequeo de tipos: no ejecutados. La constitución no los define.
- Sin secretos en el repositorio.

## Riesgos pendientes

1. **Sin prueba contra PostgreSQL real.** En especial el cálculo de horas con zona horaria y el reemplazo de plazos.
2. **Cualquiera puede modificar los plazos.** Resuelto en MDA-4b: solo operaciones modifica los plazos. Ver [PR de MDA-4b](../004b-usuarios-roles-permisos/pr.md).
3. **Tickets anteriores a MDA-4** quedan sin prioridad ni vencimiento y no se les puede asignar una (D8). Revisar si hay bases con datos antes de desplegar.
4. **Cambio incompatible en `POST /tickets`.** Cualquier cliente que cree tickets sin prioridad empieza a recibir 422.

## Revisión solicitada

- Revisar las decisiones técnicas D1 a D11 del [plan](plan.md), tomadas como propuestas.
- Confirmar los plazos por defecto y el cambio incompatible en la creación.
- Probar `docker compose up` con PostgreSQL real: crear con prioridad, cambiarla y modificar un plazo.
- Revisar MDA-1 a MDA-3 antes, porque MDA-4 depende de ellas y sus casillas del backlog siguen abiertas.
