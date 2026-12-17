# PR — MDA-7 Reportes para operaciones

**Rama:** `Curso-IA-Agus` → `main`.
**Estado:** listo para revisión humana. Los commits están solo en `Curso-IA-Agus`. No se hizo merge.
**Depende de:** MDA-1 a MDA-6 y MDA-4b. MDA-4b todavía hay que acordarla con el grupo.

## Resumen

Agrega cinco reportes de solo lectura para operaciones. Se calculan en el momento de pedirlos y no se guardan:
- **Resumen (R6):** total de tickets, abiertos y cerrados.
- **Cumplimiento del SLA (R7 a R9):** por prioridad y en total, los tickets respondidos a tiempo, los respondidos tarde, los vencidos sin respuesta, el porcentaje de cumplimiento y el promedio de horas de respuesta. Los tickets anteriores a MDA-4 no cuentan.
- **Motivos de cierre (R10):** cerrados por motivo, con los motivos sin usar en 0.
- **Escalamientos (R11, R12):** tickets en cada nivel, y escalamientos manuales y automáticos.
- **Carga por responsable (R13):** tickets abiertos y vencidos por persona, con los tickets sin responsable aparte.

Solo operaciones los ve (R1, R2). Todos aceptan un período por día de creación con `?desde=` y `?hasta=` (R3 a R5).

Decisiones de negocio del 2026-12-17. Decisiones técnicas D1 a D12 en [plan.md](plan.md). Sin dependencias nuevas ni tablas nuevas.

## Trazabilidad

Historia MDA-7 → Criterio R<n> → Test → Implementación → Commit → PR.

| Criterio | Tests | Implementación | Estado |
|---|---|---|---|
| R1 Operaciones, datos del momento | `test_r1_operaciones_ve_los_reportes` (las 5 rutas), `test_r1_reporte_refleja_los_datos_del_momento` | `reportes.ReporteService._tickets` usa el listado del momento (D12) | Cumplido |
| R2 Soporte rechazado | `test_r2_soporte_no_ve_los_reportes_403` (las 5 rutas) | `routes_reportes.router` con `solo_operaciones` (D11) | Cumplido |
| R3 Período | `test_r3_desde_y_hasta_filtran_por_dia_de_creacion`, `test_r3_solo_desde`, `test_r3_solo_hasta`, `test_r3_con_periodo_excluye_tickets_sin_fecha_de_creacion`, `test_r3_la_respuesta_repite_el_periodo`, `test_r3_sla_respeta_el_periodo`, `test_r10_respeta_el_periodo`, `test_r11_respeta_el_periodo`, `test_r13_respeta_el_periodo` | `reportes.Periodo`, `routes_reportes.periodo` (D3, D5) | Cumplido |
| R4 Sin fechas, todos | `test_r4_sin_fechas_cuenta_todos_los_tickets` | `reportes.Periodo.incluye` | Cumplido |
| R5 Fecha inválida | `test_r5_fecha_invalida_devuelve_422` (4 casos), `test_r5_desde_posterior_a_hasta_devuelve_422` | Tipo `date` de los parámetros, `reportes.Periodo.__post_init__` (D4) | Cumplido |
| R6 Resumen | `test_r6_resumen_cuenta_total_abiertos_y_cerrados`, `test_r6_resumen_sin_tickets_da_ceros` | `reportes.ReporteService.resumen` | Cumplido |
| R7 Cumplimiento por prioridad y total | `test_r7_cuenta_a_tiempo_tarde_y_vencidos_por_prioridad`, `test_r7_porcentaje_de_cumplimiento`, `test_r7_sin_tickets_porcentaje_null_y_cuatro_prioridades`, `test_r7_total_suma_las_prioridades` | `reportes.ReporteService.sla`, `reportes._cumplimiento` (D1, D6) | Cumplido |
| R8 Promedio de horas de respuesta | `test_r8_promedio_de_horas_de_respuesta`, `test_r7_total_suma_las_prioridades` | `reportes._cumplimiento` (D2) | Cumplido |
| R9 Sin tickets anteriores a MDA-4 | `test_r9_tickets_anteriores_a_mda4_no_cuentan` | `reportes.ReporteService.sla` filtra los tickets sin prioridad | Cumplido |
| R10 Motivos de cierre | `test_r10_cuenta_cerrados_por_motivo`, `test_r10_motivos_sin_usar_aparecen_con_0`, `test_r10_motivo_quitado_de_la_configuracion_sigue_apareciendo`, `test_r10_respeta_el_periodo` | `reportes.ReporteService.motivos_cierre` (D7) | Cumplido |
| R11 Tickets por nivel | `test_r11_cuenta_tickets_por_nivel`, `test_r11_sin_tickets_muestra_los_tres_niveles_en_0`, `test_r11_respeta_el_periodo` | `reportes.ReporteService.escalamientos` (D8) | Cumplido |
| R12 Manuales y automáticos | `test_r12_cuenta_escalamientos_manuales_y_automaticos` | `reportes.ReporteService.escalamientos` (D9) | Cumplido |
| R13 Carga por responsable | `test_r13_cuenta_abiertos_y_vencidos_por_responsable`, `test_r13_no_cuenta_cerrados`, `test_r13_responsables_sin_tickets_aparecen_con_0`, `test_r13_responsable_quitado_de_la_configuracion_sigue_apareciendo`, `test_r13_tickets_sin_responsable_van_aparte`, `test_r13_respeta_el_periodo` | `reportes.ReporteService.carga_por_responsable`, `reportes._carga` (D10) | Cumplido |

## Commits

| Tarea | Commit | Mensaje |
|---|---|---|
| Spec | `0f63136` | MDA-7: spec reportes para operaciones |
| Plan | `de87863` | MDA-7: plan y tareas |
| T1 | `4c3aea6` | MDA-7 T1: base, permisos y resumen |
| T2 | `b41a2bd` | MDA-7 T2: R3 y R5 periodo |
| T3 | `4630ce0` | MDA-7 T3: R7, R8 y R9 cumplimiento del SLA |
| T4 | `e0fd3a9` | MDA-7 T4: R10 motivos de cierre |
| T5 | `b714740` | MDA-7 T5: R11 y R12 escalamientos |
| T6 | `46ceb98` | MDA-7 T6: R13 carga por responsable |
| T7 | commit `MDA-7 T7` en `Curso-IA-Agus` | MDA-7 T7: trazabilidad, cobertura y texto del PR |

## API nueva

Todas con `GET`, solo para operaciones, con `?desde=AAAA-MM-DD` y `?hasta=AAAA-MM-DD` opcionales. Formatos de respuesta en [plan.md](plan.md#a-enfoque).

| Reporte | Ruta | Éxito | Rechazos |
|---|---|---|---|
| Resumen | `/reportes/resumen` | 200 | 401 sin sesión; 403 soporte; 422 período inválido |
| Cumplimiento del SLA | `/reportes/sla` | 200 | Ídem |
| Motivos de cierre | `/reportes/motivos-cierre` | 200 | Ídem |
| Escalamientos | `/reportes/escalamientos` | 200 | Ídem |
| Carga por responsable | `/reportes/carga-por-responsable` | 200 | Ídem |

## Cambios que afectan historias anteriores

- Ninguna regla anterior cambió y ningún test anterior se modificó.
- Los reportes leen los responsables y los motivos de cierre de la misma configuración que MDA-2 y MDA-3.

## Desviaciones respecto del plan

- **Tests de permisos automáticos.** Los tests de R1 y R2 recorren todas las rutas que empiezan con `/reportes`, así que cubren cada reporte nuevo sin tener que agregarlo a mano.
- **Dos formatos de error 422.** Con `desde` posterior a `hasta`, el mensaje es propio: "La fecha desde no puede ser posterior a la fecha hasta". Con una fecha mal escrita, el detalle es el estándar de FastAPI, igual que en los demás datos inválidos de la API.
- **Tests agregados** a los del plan:
  - el caso `2026-02-30`;
  - escalamientos sin tickets;
  - responsable quitado de la configuración.
- No hubo tests de caracterización: todos los tests nuevos fallaron antes de su implementación.

## Tests ejecutados

- Comando: `pytest` (Python 3.12.10).
- Resultado: **276 passed**, 0 failed. Son 37 tests nuevos más los 239 de MDA-1 a MDA-6.
- Duración: unos 3 minutos. La mayor parte es el cifrado de contraseñas de MDA-4b.
- La advertencia de deprecación de `httpx` en el `TestClient` de Starlette ya estaba antes.
- Los tests corren sobre SQLite. **No se probó contra PostgreSQL real**: la máquina de desarrollo no tiene Docker.

## Cobertura

`pytest --cov=mesa_de_ayuda`: **100%** (785 statements, 0 missed).

## Calidad y seguridad

- Linter y chequeo de tipos: no ejecutados. La constitución no los define.
- Sin secretos en el repositorio.
- Los reportes devuelven solo cantidades, nombres de responsables y motivos. No exponen contraseñas, tokens ni el contenido de los tickets.

## Riesgos pendientes

1. **Sin prueba contra PostgreSQL real.**
2. **Rendimiento.** Cada reporte lee todos los tickets y cuenta en memoria (D12). Alcanza para el curso. Con muchos tickets convendría calcular en la base. Es el mismo riesgo que el listado de MDA-6.
3. **Fórmulas a validar.** El porcentaje de cumplimiento (D1) y qué cuenta en cada reporte (D7 a D10) son propuestas. Conviene que operaciones las confirme con un ejemplo real.

## Revisión solicitada

- Revisar las decisiones técnicas D1 a D12 del [plan](plan.md), tomadas como propuestas. En especial la fórmula del porcentaje de cumplimiento.
- Probar `docker compose up` con PostgreSQL real: crear y cerrar algunos tickets, escalar uno, y pedir los cinco reportes con y sin período.
- Revisar MDA-1 a MDA-6 antes, porque esta historia depende de ellas.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
