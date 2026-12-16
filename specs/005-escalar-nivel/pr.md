# PR — MDA-5 Escalar de nivel (1, 2 y 3)

**Rama:** `Curso-IA-Agus` → `main`.
**Estado:** listo para revisión humana. Los commits están solo en `Curso-IA-Agus`. No se hizo merge.
**Depende de:** MDA-4b, que todavía hay que acordar con el grupo. Esta historia usa su sesión para saber quién escala.

## Resumen

Agrega el escalamiento manual de tickets en tres niveles:
- **Nivel inicial (R1):** todo ticket empieza en nivel 1, también los creados antes de MDA-5.
- **Cambiar de nivel (R2, R3):** se sube o se baja de a un nivel, con un motivo. Cada cambio queda en un historial con el nivel anterior, el nivel nuevo, el motivo, la fecha y hora y el usuario de la sesión.
- **Rechazos (R4 a R7):**
  - un salto de nivel o un nivel fuera de 1 a 3;
  - un ticket con respuesta o cerrado;
  - un ticket inexistente;
  - un pedido sin motivo.
  Ningún rechazo modifica el ticket.
- **Efectos (R8):** escalar no cambia el responsable, la prioridad ni el vencimiento.
- **Consultar (R9):** obtener y listar tickets devuelven el nivel actual y el historial.

Decisiones de negocio del 2026-12-16. Decisiones técnicas D1 a D9 en [plan.md](plan.md). Sin dependencias nuevas.

## Trazabilidad

Historia MDA-5 → Criterio R<n> → Test → Implementación → Commit → PR.

| Criterio | Tests | Implementación | Estado |
|---|---|---|---|
| R1 Nivel inicial 1 | `test_r1_ticket_nuevo_esta_en_nivel_1`, `test_r1_ticket_anterior_a_mda5_esta_en_nivel_1` | `service._a_ticket` deduce el nivel, `service.NIVEL_INICIAL` (D1) | Cumplido |
| R2 Cambiar al nivel contiguo | `test_r2_sube_de_nivel_1_a_2`, `test_r2_sube_hasta_nivel_3_y_baja_a_2`, `test_r2_escalamientos_simultaneos_devuelven_409`, `test_r2_soporte_puede_escalar`, `test_r2_escalar_sin_sesion_devuelve_401_sin_cambios` | `routes.escalar_ticket`, `service.TicketService.escalar`, `schemas.EscalamientoCreate` (D2, D6, D7) | Cumplido |
| R3 Historial | `test_r3_historial_guarda_niveles_motivo_hora_y_usuario`, `test_r3_historial_conserva_el_orden` | Tabla `escalamientos`, `repository.SqlTicketRepository.add_escalamiento`, `schemas.Escalamiento` (D8, D9) | Cumplido |
| R4 Nivel no contiguo o fuera de 1 a 3 | `test_r4_saltar_de_1_a_3_devuelve_409_sin_cambios`, `test_r4_saltar_de_3_a_1_devuelve_409_sin_cambios`, `test_r4_mismo_nivel_devuelve_409`, `test_r4_bajar_de_nivel_1_devuelve_422`, `test_r4_subir_de_nivel_3_devuelve_422`, `test_r4_nivel_no_entero_devuelve_422` (4 casos), `test_r4_sin_nivel_devuelve_422` | `service.TicketService.escalar` (409), `schemas.EscalamientoCreate` (422) (D3) | Cumplido |
| R5 Ticket con respuesta | `test_r5_escalar_ticket_respondido_devuelve_409_sin_cambios`, `test_r5_escalar_ticket_cerrado_devuelve_409` | `service.TicketService.escalar` | Cumplido |
| R6 Ticket inexistente | `test_r6_escalar_ticket_inexistente_devuelve_404` (2 casos) | `service.TicketService._existente` | Cumplido. Test de caracterización |
| R7 Sin motivo | `test_r7_sin_motivo_devuelve_422_sin_cambios` (3 casos), `test_r7_motivo_demasiado_largo_devuelve_422`, `test_r7_motivo_de_2000_caracteres_se_acepta` | `schemas.EscalamientoCreate` (D4) | Cumplido |
| R8 Mantiene responsable, prioridad y vencimiento | `test_r8_escalar_mantiene_responsable_prioridad_y_vencimiento` | `service.TicketService.escalar` solo agrega un escalamiento | Cumplido. Test de caracterización |
| R9 Consultar nivel e historial | `test_r9_ticket_nuevo_no_tiene_escalamientos`, `test_r9_obtener_devuelve_nivel_e_historial` | `repository.SqlTicketRepository._completar`, `schemas.Ticket` | Cumplido |

## Commits

| Tarea | Commit | Mensaje |
|---|---|---|
| Spec | `40f35fb` | MDA-5: spec escalar de nivel |
| Plan | `d710bbf` | MDA-5: plan y tareas |
| T1 | `63384b9` | MDA-5 T1: base, nivel inicial y formato del ticket |
| T2 | `d93a9a1` | MDA-5 T2: R2, R3 y R9 subir y bajar de nivel con historial |
| T3 | `28864f4` | MDA-5 T3: R4, R6 y R7 rechazos por datos y niveles |
| T4 | `8371f32` | MDA-5 T4: R5 no escalar despues de responder y carrera |
| T5 | `52079ac` | MDA-5 T5: R8 efectos y permisos (tests de caracterizacion) |
| T6 | commit `MDA-5 T6` en `Curso-IA-Agus` | MDA-5 T6: trazabilidad, cobertura y texto del PR |

## API nueva o modificada

| Operación | Ruta | Rol | Éxito | Rechazos |
|---|---|---|---|---|
| Cambiar de nivel | `POST /tickets/{id}/escalamiento` `{"nivel": 2, "motivo": "…"}` | Soporte u operaciones | 200 con el ticket | 401 sin sesión; 404 ticket inexistente; 422 nivel o motivo inválidos; 409 nivel no contiguo, mismo nivel, ticket con respuesta o pedido simultáneo |
| Obtener y listar | `GET /tickets/{id}`, `GET /tickets` | Soporte u operaciones | Suman `nivel` y `escalamientos` | Sin cambios |

## Cambios que afectan historias anteriores

- **El ticket suma dos campos:** `nivel` y `escalamientos`. Los clientes que ignoran campos desconocidos no se ven afectados.
- **Tabla nueva `escalamientos`.** Las tablas anteriores no cambian y no hacen falta migraciones.
- **Ningún test anterior cambió.** Los 171 tests de MDA-1 a MDA-4b pasan igual.

## Desviaciones respecto del plan

- **Orden de controles con un cuerpo inválido.** El plan (D5) pone la existencia del ticket antes que los datos. Pero FastAPI valida el formato del cuerpo antes de buscar el ticket. Por eso un pedido con nivel o motivo inválidos sobre un ticket inexistente recibe 422 y no 404. Es el mismo comportamiento que el cambio de prioridad de MDA-4. Con un cuerpo válido, el orden es el del plan.
- **Tests que pasaron antes de su tarea (tests de caracterización):**
  - En T3, los casos `2.5`, `null`, sin nivel, sin motivo y el motivo de 2000 caracteres. Los tipos de los schemas ya los resolvían. También el ticket inexistente, que ya resolvía `_existente`.
  - En T5, los tres tests. Escalar no toca otros datos, y la ruta nueva exige sesión porque está en el router protegido de MDA-4b.
- **Tests agregados** a los del plan:
  - bajar de 3 a 1;
  - nivel booleano (`true`);
  - sin nivel;
  - ID con formato inválido;
  - motivo de exactamente 2000 caracteres;
  - escalar sin sesión.

## Tests ejecutados

- Comando: `pytest` (Python 3.12.10).
- Resultado: **202 passed**, 0 failed. Son 31 tests nuevos más los 171 de MDA-1 a MDA-4b.
- Duración: unos 2 minutos. La mayor parte es el cifrado de contraseñas de MDA-4b.
- La advertencia de deprecación de `httpx` en el `TestClient` de Starlette ya estaba antes.
- Los tests corren sobre SQLite. **No se probó contra PostgreSQL real**: la máquina de desarrollo no tiene Docker.

## Cobertura

`pytest --cov=mesa_de_ayuda`: **100%** (601 statements, 0 missed).

## Calidad y seguridad

- Linter y chequeo de tipos: no ejecutados. La constitución no los define.
- Sin secretos en el repositorio.
- El usuario del historial sale de la sesión, no del cuerpo del pedido. Así nadie puede escalar en nombre de otra persona.

## Riesgos pendientes

1. **Sin prueba contra PostgreSQL real.** En especial la clave compuesta (ticket, número de orden) de `escalamientos`, que frena los pedidos simultáneos.
2. **Depende de MDA-4b.** Si el grupo no acepta esa historia, el usuario del historial no tendría de dónde salir.
3. **Usuario en `null` reservado para MDA-6** (D8). En MDA-5 nunca queda vacío. Si el grupo decide que MDA-6 registre un usuario de sistema, la columna puede quedar sin cambios.

## Revisión solicitada

- Revisar las decisiones técnicas D1 a D9 del [plan](plan.md), tomadas como propuestas.
- Confirmar que un 422 antes que un 404 con cuerpos inválidos es aceptable (ver Desviaciones).
- Probar `docker compose up` con PostgreSQL real: crear un ticket, subirlo a nivel 2 y a nivel 3, bajarlo a 2 y ver el historial.
- Revisar MDA-1 a MDA-4b antes, porque esta historia depende de ellas.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
