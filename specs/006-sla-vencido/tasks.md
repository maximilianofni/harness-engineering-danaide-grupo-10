# Tareas — MDA-6 SLA vencido: marcar y escalar

Sigue [plan.md](plan.md) y [spec.md](spec.md). Cada tarea sigue el ciclo: test en RED, implementación mínima en GREEN, suite completa, marcar la tarea y un commit propio con formato `MDA-6 Tn: descripción` en la rama `Curso-IA-Agus`.

Estimaciones en horas, de referencia.

## T1 — Base: configuración, reloj y formato del ticket

- **Descripción.** Leer `MESA_DE_AYUDA_MINUTOS_REVISION_SLA` (5 por defecto, entero mayor que cero). Agregar `reloj_vencimientos` a `create_app` y a los tests (D8). El ticket pasa a devolver `vencido`: `false` en un ticket nuevo y en uno anterior a MDA-4 (D3). Sumar la variable a `.env.example` y `docker-compose.yml`.
- **Criterios R<n>.** R8 (configuración), R10 (parcial).
- **Dependencias.** MDA-5.
- **Estimación.** 1 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_config_minutos_de_revision_por_defecto_son_5`.
  - `test_config_lee_minutos_de_revision_del_entorno`.
  - `test_config_rechaza_minutos_de_revision_invalidos`: `0`, `-1`, `cinco`.
  - `test_r10_ticket_nuevo_no_esta_vencido`.
  - `test_r10_ticket_anterior_a_mda4_no_esta_vencido`: D3.

- [x] T1 — Base: configuración, reloj y formato del ticket.

## T2 — R1, R2, R3 y R10: marca de vencido

- **Descripción.** Calcular la marca según D1 y D2, en obtener y en listar.
- **Criterios R<n>.** R1, R2, R3, R10.
- **Dependencias.** T1.
- **Estimación.** 1,5 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r1_ticket_sin_respuesta_pasado_el_vencimiento_esta_vencido`.
  - `test_r1_justo_en_el_vencimiento_no_esta_vencido`: D2.
  - `test_r2_respondido_tarde_sigue_vencido`.
  - `test_r2_respondido_tarde_y_cerrado_sigue_vencido`.
  - `test_r3_respondido_a_tiempo_no_queda_vencido`: también después del vencimiento.
  - `test_r1_cambiar_a_prioridad_con_plazo_mas_largo_quita_la_marca`: D1.
  - `test_r10_listar_devuelve_la_marca`.

- [x] T2 — R1, R2, R3 y R10: marca de vencido.

## T3 — R4, R5, R7 y R9: escalar los vencidos

- **Descripción.** Método del servicio que revisa todos los tickets y sube un nivel a cada vencido sin respuesta, en nivel 1 o 2, que no haya escalado automáticamente. Guarda el escalamiento con motivo `SLA vencido`, sin usuario y con la hora de la revisión.
- **Criterios R<n>.** R4, R5, R7, R9.
- **Dependencias.** T2.
- **Estimación.** 1,5 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r4_revision_sube_un_nivel_al_ticket_vencido`: de 1 a 2 y de 2 a 3.
  - `test_r4_revision_no_escala_tickets_no_vencidos_ni_respondidos`: no vencido, respondido tarde, anterior a MDA-4.
  - `test_r5_historial_guarda_sla_vencido_sin_usuario`.
  - `test_r7_ticket_vencido_en_nivel_3_queda_en_3_y_vencido`.
  - `test_r9_escalar_por_vencimiento_mantiene_responsable_prioridad_y_vencimiento`.

- [x] T3 — R4, R5, R7 y R9: escalar los vencidos.

## T4 — R6: una sola vez

- **Descripción.** No volver a escalar un ticket que ya escaló automáticamente (D4), aunque una persona lo haya bajado. Si choca con un escalamiento manual simultáneo, saltear el ticket sin error (D7).
- **Criterios R<n>.** R6.
- **Dependencias.** T3.
- **Estimación.** 1 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r6_segunda_revision_no_vuelve_a_escalar`.
  - `test_r6_bajado_por_una_persona_no_vuelve_a_subir`.
  - `test_r6_escalado_a_mano_antes_de_vencer_escala_igual_al_vencer`: un escalamiento manual no cuenta como automático.
  - `test_r6_choque_con_escalamiento_manual_se_saltea_sin_error`: con un repositorio que simula la carrera; los demás tickets se escalan igual.

- [x] T4 — R6: una sola vez.

## T5 — R8: revisor periódico

- **Descripción.** Tarea de fondo que llama a la revisión al arrancar y después cada N minutos, se detiene al cerrar la aplicación y sigue funcionando si una revisión falla (D5, D6). `create_app` la arranca con la aplicación.
- **Criterios R<n>.** R8.
- **Dependencias.** T3.
- **Estimación.** 1,5 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r8_revisor_revisa_al_arrancar_y_cada_intervalo`: intervalo de milisegundos y servicio de prueba.
  - `test_r8_revisor_sigue_despues_de_un_error`: D6.
  - `test_r8_revisor_se_detiene_al_cerrar`.
  - `test_r8_la_aplicacion_escala_un_vencido_al_arrancar`: de punta a punta.

- [x] T5 — R8: revisor periódico.

## T6 — R11 y R12: orden y filtro del listado

- **Descripción.** Ordenar el listado según D9 y agregar el filtro `vencido` según D10.
- **Criterios R<n>.** R11, R12.
- **Dependencias.** T2.
- **Estimación.** 1 h.
- **Crítica.** No.
- **Casos de prueba.**
  - `test_r11_vencidos_sin_respuesta_primero_del_mas_atrasado`.
  - `test_r11_respondidos_tarde_van_en_orden_de_creacion`.
  - `test_r11_sin_vencidos_mantiene_el_orden_de_creacion`: los tests de MDA-1 siguen igual.
  - `test_r12_filtrar_vencidos`.
  - `test_r12_filtrar_no_vencidos`.
  - `test_r12_filtro_invalido_devuelve_422`.

- [x] T6 — R11 y R12: orden y filtro del listado.

## T7 — Trazabilidad, cobertura y PR

- **Descripción.** Tabla criterio, test, implementación y estado. Medir cobertura. Escribir `pr.md`. Actualizar la sección 6 del spec con los tests.
- **Criterios R<n>.** R1 a R12.
- **Dependencias.** T1 a T6.
- **Estimación.** 1 h.
- **Crítica.** No.
- **Casos de prueba.** No aplica. Verificación: la suite completa en verde y la tabla con todos los criterios cubiertos.

- [ ] T7 — Trazabilidad, cobertura y PR.
