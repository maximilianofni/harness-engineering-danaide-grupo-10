# PR — MDA-1 Crear y consultar tickets

**Rama:** `Curso-IA-Agus` → `main`.
**Estado:** los commits T1 a T7 ya están en `origin/main` sin haber pasado por Merge Request (ver "Revisión solicitada"). Pendiente la revisión humana a posteriori.

## Resumen

Implementa la API de tickets de soporte de MDA-1: crear (R1), obtener por ID (R2), listar (R3), conservar durante la ejecución (R4) y separar obtener de listar (R5). Persistencia en memoria (D1). Contrato del ticket (D8) confirmado el 2026-12-11.

## Trazabilidad

Historia MDA-1 → Criterio R<n> → Test → Implementación → Commit → PR.

| Criterio | Test | Implementación | Estado |
|---|---|---|---|
| R1 Crear ticket | `test_r1_crea_ticket_y_devuelve_201_con_id`, `test_r1_rechaza_creacion_sin_campos_obligatorios`, `test_r1_rechaza_titulo_vacio`, `test_r1_rechazo_no_persiste_ticket`, `test_r1_rechaza_titulo_de_solo_espacios` | `routes.crear_ticket`, `service.TicketService.create`, `schemas.TicketCreate`, `repository.InMemoryTicketRepository.add` | Cumplido |
| R2 Obtener ticket | `test_r2_devuelve_ticket_existente`, `test_r2_id_inexistente_devuelve_404`, `test_r2_id_con_formato_invalido_devuelve_404` | `routes.obtener_ticket`, `service.TicketService.get`, `repository.InMemoryTicketRepository.get` | Cumplido |
| R3 Listar tickets | `test_r3_lista_vacia_devuelve_200_con_lista_vacia`, `test_r3_lista_todos_los_tickets_creados`, `test_r3_lista_tickets_en_orden_de_creacion` | `routes.listar_tickets`, `service.TicketService.list`, `repository.InMemoryTicketRepository.list` | Cumplido |
| R4 Conservar ticket | `test_r4_ticket_creado_se_puede_consultar_despues`, `test_r4_ticket_creado_aparece_en_listado` | `repository.InMemoryTicketRepository` (dict en memoria) | Cumplido en alcance de proceso (D1). Tests de caracterización |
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

## Decisiones técnicas

- **D1** Persistencia en memoria, durante la ejecución del proceso. **Desvío de la constitución** (que fija PostgreSQL). Requiere revisión humana.
- **D2** IDs UUID generados por el servidor.
- **D3** `POST /tickets` devuelve 201 con el ticket. Confirmar con Martín.
- **D4** Ticket inexistente o ID con formato inválido → 404. El ID se recibe como texto y se parsea en el servicio, para evitar el 422 por defecto de FastAPI.
- **D5** Listado vacío → 200 con `[]`.
- **D6** Datos inválidos al crear → 422, sin persistir.
- **D7** Orden de creación. El orden de inserción del `dict` ya es estricto, así que no hace falta el desempate por ID.
- **D8** `titulo` obligatorio y no vacío; `descripcion` opcional. Confirmada el 2026-12-11.
- **D9** (propuesta, a revisar por el grupo) Un título de solo espacios cuenta como vacío → 422. El título se guarda tal como llega, sin recortar espacios.

## Desviaciones respecto del plan

- **T2 parcial, cerrada en T4.** El test de no-persistencia de R1 necesita el listado de R3.
- **T5 y T6 sin RED demostrable.** Los tests pasan sin código nuevo, porque el comportamiento ya queda cubierto por T2 a T4. Se commitearon como tests de caracterización, con decisión aprobada.
- **D7 sin desempate por ID.** No hace falta, por el orden de inserción.

## Cambios en el spec

Solo la sección 6 (trazabilidad) de `specs/001-tickets/spec.md`, que decía que no había tests y ahora enlaza los tests de cada `R<n>`. Los criterios no cambiaron. El contrato del ticket (D8) está en `plan.md`, no en el spec.

## Tests ejecutados

- Comando: `pytest` (Python 3.12.10, pytest 9.2.0).
- Resultado: **17 passed**, 0 failed.
- Antes de cada implementación se mostró el RED (T1: `ModuleNotFoundError`; T2, T3 y T4: 404/405 por ruta inexistente; T8: 201 en vez de 422 para un título de solo espacios).

## Cobertura

`pytest --cov=mesa_de_ayuda`: **100%** (78 statements, 0 missed). La constitución no fija un mínimo; el 80% de la consigna no aplica formalmente.

## Calidad y seguridad

- Linter y chequeo de tipos: no ejecutados. La constitución no los define.
- Sin secretos en el repositorio. `.env` está en `.gitignore`. Solo se usan datos sintéticos.

## Riesgos pendientes

1. **D8 confirmada** el 2026-12-11. Sin riesgo pendiente.
2. **Título de solo espacios.** Resuelto en T8 con D9 (propuesta). Se rechaza con 422.
3. **Persistencia.** Los tickets se pierden al reiniciar el proceso (D1). R4 cubre solo la ejecución.
4. **Preguntas abiertas del spec (sección 5).** Uso del listado por operaciones (Sofía), campos devueltos por R2 y R3 (Martín), retención (Lucía).
5. **Desvío de la constitución en D1.** PostgreSQL queda para una fase posterior.

## Revisión solicitada

- Revisar a posteriori los commits `ba74ada` a `d745df1`, que entraron a `main` sin Merge Request. La constitución (sección 5, punto 9) exige revisión humana antes de marcar la fase.
- Aprobar el desvío D1 o pedir PostgreSQL antes del merge.
- Revisar D9 (título de solo espacios → 422), tomada como propuesta.
