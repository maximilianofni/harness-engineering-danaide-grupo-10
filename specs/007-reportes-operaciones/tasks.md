# Tareas — MDA-7 Reportes para operaciones

Sigue [plan.md](plan.md) y [spec.md](spec.md). Cada tarea sigue el ciclo: test en RED, implementación mínima en GREEN, suite completa, marcar la tarea y un commit propio con formato `MDA-7 Tn: descripción` en la rama `Curso-IA-Agus`.

Estimaciones en horas, de referencia.

## T1 — Base, permisos y resumen

- **Descripción.** Módulo de reportes y rutas bajo `/reportes`, solo para operaciones (D11). Reporte de resumen sin período (R4, R6). Datos del momento (R1).
- **Criterios R<n>.** R1, R2, R4, R6.
- **Dependencias.** MDA-6.
- **Estimación.** 1,5 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r6_resumen_cuenta_total_abiertos_y_cerrados`.
  - `test_r6_resumen_sin_tickets_da_ceros`.
  - `test_r4_sin_fechas_cuenta_todos_los_tickets`: incluido uno anterior a MDA-4 (D5).
  - `test_r1_reporte_refleja_los_datos_del_momento`: cerrar un ticket cambia el resumen siguiente.
  - `test_r2_soporte_no_ve_los_reportes_403`: en las cinco rutas, a medida que existan.
  - `test_r1_operaciones_ve_los_reportes`.

- [x] T1 — Base, permisos y resumen.

## T2 — R3 y R5: período

- **Descripción.** Parámetros `desde` y `hasta` en todos los reportes, por día de creación en UTC, inclusivos (D3). Tickets sin fecha de creación fuera si hay período (D5). Fecha inválida o `desde` posterior a `hasta` → 422 (D4). Las respuestas repiten el período.
- **Criterios R<n>.** R3, R5.
- **Dependencias.** T1.
- **Estimación.** 1,5 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r3_desde_y_hasta_filtran_por_dia_de_creacion`: los dos bordes inclusivos.
  - `test_r3_solo_desde`.
  - `test_r3_solo_hasta`.
  - `test_r3_con_periodo_excluye_tickets_sin_fecha_de_creacion`.
  - `test_r3_la_respuesta_repite_el_periodo`.
  - `test_r5_fecha_invalida_devuelve_422`: `2026-13-01`, `ayer`, `01/12/2026`.
  - `test_r5_desde_posterior_a_hasta_devuelve_422`.

- [x] T2 — R3 y R5: período.

## T3 — R7, R8 y R9: cumplimiento del SLA

- **Descripción.** Reporte por prioridad y total: a tiempo, tarde, vencidos sin respuesta, porcentaje (D1) y promedio de horas de respuesta (D2). Siempre las cuatro prioridades (D6). Sin tickets anteriores a MDA-4 (R9).
- **Criterios R<n>.** R7, R8, R9.
- **Dependencias.** T2.
- **Estimación.** 2 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r7_cuenta_a_tiempo_tarde_y_vencidos_por_prioridad`.
  - `test_r7_porcentaje_de_cumplimiento`: no cuenta los sin respuesta todavía en plazo.
  - `test_r7_sin_tickets_porcentaje_null_y_cuatro_prioridades`.
  - `test_r7_total_suma_las_prioridades`.
  - `test_r8_promedio_de_horas_de_respuesta`: por prioridad y total; `null` sin respondidos.
  - `test_r9_tickets_anteriores_a_mda4_no_cuentan`.
  - `test_r3_sla_respeta_el_periodo`.

- [x] T3 — R7, R8 y R9: cumplimiento del SLA.

## T4 — R10: motivos de cierre

- **Descripción.** Cantidad de cerrados por motivo, con los motivos de la configuración en 0 y los que ya no están en la lista al final (D7).
- **Criterios R<n>.** R10.
- **Dependencias.** T2.
- **Estimación.** 1 h.
- **Crítica.** No.
- **Casos de prueba.**
  - `test_r10_cuenta_cerrados_por_motivo`.
  - `test_r10_motivos_sin_usar_aparecen_con_0`.
  - `test_r10_motivo_quitado_de_la_configuracion_sigue_apareciendo`.
  - `test_r10_respeta_el_periodo`.

- [ ] T4 — R10: motivos de cierre.

## T5 — R11 y R12: escalamientos

- **Descripción.** Tickets por nivel actual, siempre los niveles 1, 2 y 3 (D8). Escalamientos manuales y automáticos (D9).
- **Criterios R<n>.** R11, R12.
- **Dependencias.** T2.
- **Estimación.** 1 h.
- **Crítica.** No.
- **Casos de prueba.**
  - `test_r11_cuenta_tickets_por_nivel`: incluye cerrados.
  - `test_r12_cuenta_escalamientos_manuales_y_automaticos`: subidas y bajadas.
  - `test_r11_respeta_el_periodo`.

- [ ] T5 — R11 y R12: escalamientos.

## T6 — R13: carga por responsable

- **Descripción.** Tickets abiertos y vencidos por responsable actual; todos los responsables de la configuración; tickets sin responsable aparte (D10).
- **Criterios R<n>.** R13.
- **Dependencias.** T2.
- **Estimación.** 1 h.
- **Crítica.** No.
- **Casos de prueba.**
  - `test_r13_cuenta_abiertos_y_vencidos_por_responsable`: usa el responsable actual tras reasignar.
  - `test_r13_no_cuenta_cerrados`.
  - `test_r13_responsables_sin_tickets_aparecen_con_0`.
  - `test_r13_tickets_sin_responsable_van_aparte`.
  - `test_r13_respeta_el_periodo`.

- [ ] T6 — R13: carga por responsable.

## T7 — Trazabilidad, cobertura y PR

- **Descripción.** Tabla criterio, test, implementación y estado. Medir cobertura. Escribir `pr.md`. Actualizar la sección 6 del spec con los tests.
- **Criterios R<n>.** R1 a R13.
- **Dependencias.** T1 a T6.
- **Estimación.** 1 h.
- **Crítica.** No.
- **Casos de prueba.** No aplica. Verificación: la suite completa en verde y la tabla con todos los criterios cubiertos.

- [ ] T7 — Trazabilidad, cobertura y PR.
