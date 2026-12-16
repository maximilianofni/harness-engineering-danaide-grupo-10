# Tareas — MDA-4 SLA por prioridad

Sigue [plan.md](plan.md) y [spec.md](spec.md). Cada tarea sigue el ciclo: test en RED, implementación mínima en GREEN, suite completa, marcar la tarea y un commit propio con formato `MDA-4 Tn: descripción` en la rama `Curso-IA-Agus`.

Estimaciones en horas, de referencia.

## T1 — Base: plazos por defecto y consulta de plazos

- **Descripción.** Leer los plazos por defecto de `MESA_DE_AYUDA_PLAZOS_POR_DEFECTO`, con los valores del spec si no está (D2), y agregarla a `.env.example` y `docker-compose.yml`. Crear las tablas `slas` y `plazos`. `GET /configuracion/plazos` devuelve los plazos vigentes.
- **Criterios R<n>.** R8, R9.
- **Dependencias.** MDA-3.
- **Estimación.** 1,5 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_config_lee_los_plazos_del_entorno`: `critica=2, alta=6` se lee como `{"critica": 2, "alta": 6}` y el resto toma el valor del spec.
  - `test_config_sin_plazos_usa_los_del_spec`.
  - `test_r8_plazos_por_defecto`: `GET /configuracion/plazos` devuelve 4, 8, 24 y 72.
  - `test_r9_consultar_plazos_devuelve_cada_prioridad`.

- [x] T1 — Base: plazos por defecto y consulta de plazos. RED: faltaban `plazos_por_defecto` en la configuración y la ruta `/configuracion/plazos`. GREEN: 83 passed. Se sumó `test_config_rechaza_plazos_invalidos`: la API no arranca con una variable mal escrita.

## T2 — R1, R3 y R13: crear con prioridad y vencimiento

- **Descripción.** `POST /tickets` recibe la prioridad, guarda creación, prioridad y vencimiento en la misma transacción (D9) y los devuelve. Adaptar los tests de MDA-1 a MDA-3 para crear con prioridad y para la hora que ahora consume la creación (D10, D11).
- **Criterios R<n>.** R1, R3, R13.
- **Dependencias.** T1.
- **Estimación.** 2,5 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r1_crea_ticket_con_prioridad`: 201 y `prioridad` es la pedida.
  - `test_r3_vencimiento_es_creacion_mas_plazo`: con `alta`, `vence_en` es `creado_en` + 8 h.
  - `test_r3_cada_prioridad_usa_su_plazo`: las cuatro prioridades.
  - `test_r13_obtener_devuelve_prioridad_creacion_y_vencimiento`: también en `GET /tickets`.

- [x] T2 — R1, R3 y R13: crear con prioridad y vencimiento. RED: 7 tests fallaban; el ticket no tenía prioridad, creación ni vencimiento. GREEN: 90 passed. Se adaptaron 12 archivos de tests de MDA-1 a MDA-3: crean tickets con `"prioridad": "media"` (D11) y las horas esperadas en MDA-2 y MDA-3 se corrieron un minuto, porque crear el ticket ahora usa el reloj (D10). Ninguna regla anterior cambió.

## T3 — R2: prioridad obligatoria al crear

- **Descripción.** Crear sin prioridad o con una prioridad fuera de la lista → 422 sin crear el ticket.
- **Criterios R<n>.** R2.
- **Dependencias.** T2.
- **Estimación.** 0,5 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r2_crear_sin_prioridad_devuelve_422_y_no_crea`.
  - `test_r2_prioridad_fuera_de_la_lista_devuelve_422_y_no_crea`.
  - `test_r2_prioridad_con_tilde_o_mayusculas_devuelve_422`: D1.
- **Nota.** Puede ser un test de caracterización si el schema de T2 ya exige la prioridad. Si no hay RED, se registra.

- [x] T3 — R2: prioridad obligatoria al crear. **Nota:** tests de caracterización, como estaba previsto. Pasan sin código nuevo, porque desde T2 el schema exige la prioridad y solo acepta los cuatro valores de la lista. Por eso no hubo RED demostrable. GREEN: 96 passed.

## T4 — R4, R6 y R7: cambiar la prioridad

- **Descripción.** `PUT /tickets/{id}/prioridad` cambia la prioridad de un ticket sin respuesta y recalcula el vencimiento desde la creación. Ticket inexistente → 404. Prioridad faltante o fuera de la lista → 422.
- **Criterios R<n>.** R4, R6, R7.
- **Dependencias.** T2.
- **Estimación.** 1,5 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r4_cambiar_prioridad_recalcula_vencimiento_desde_la_creacion`.
  - `test_r4_cambiar_prioridad_de_ticket_asignado_sin_respuesta`.
  - `test_r6_cambiar_prioridad_de_ticket_inexistente_devuelve_404`.
  - `test_r7_cambiar_sin_prioridad_devuelve_422_sin_cambios`.
  - `test_r7_cambiar_a_prioridad_fuera_de_la_lista_devuelve_422_sin_cambios`.

- [x] T4 — R4, R6 y R7: cambiar la prioridad. RED: 4 de 5 tests fallaban, la ruta no existía. `test_r6_cambiar_prioridad_de_ticket_inexistente_devuelve_404` pasaba antes de tiempo, porque la ruta no existía y daba 404 por eso; desde T4 da 404 porque el ticket no existe. GREEN: 101 passed.

## T5 — R5: no cambiar la prioridad después de responder

- **Descripción.** Cambiar la prioridad de un ticket con respuesta, o cerrado, → 409 sin cambios. Ticket anterior a MDA-4 → 409 (D8).
- **Criterios R<n>.** R5.
- **Dependencias.** T4.
- **Estimación.** 1 h.
- **Crítica.** No.
- **Casos de prueba.**
  - `test_r5_cambiar_prioridad_de_ticket_respondido_devuelve_409_sin_cambios`.
  - `test_r5_cambiar_prioridad_de_ticket_cerrado_devuelve_409`.
  - `test_ticket_anterior_a_mda4_devuelve_nulos_y_no_cambia_prioridad`: D8.

- [x] T5 — R5: no cambiar la prioridad después de responder. RED: el cambio se aceptaba en tickets respondidos y cerrados, y en un ticket anterior a MDA-4 daba un error interno. GREEN: 104 passed.

## T6 — R10, R11 y R12: modificar un plazo

- **Descripción.** `PUT /configuracion/plazos/{prioridad}` guarda un plazo nuevo y devuelve todos los vigentes. Prioridad fuera de la lista u horas inválidas → 422 sin cambios. Los tickets existentes conservan su vencimiento; los nuevos y los que cambian de prioridad usan el plazo nuevo.
- **Criterios R<n>.** R10, R11, R12.
- **Dependencias.** T4.
- **Estimación.** 2 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r10_modificar_plazo_cambia_el_plazo_vigente`.
  - `test_r10_plazo_modificado_se_usa_al_crear`.
  - `test_r10_plazo_modificado_se_usa_al_cambiar_prioridad`.
  - `test_r10_plazo_modificado_sobrevive_al_reinicio`: D3.
  - `test_r11_prioridad_fuera_de_la_lista_devuelve_422_sin_cambios`.
  - `test_r11_horas_invalidas_devuelven_422_sin_cambios`: `0`, `-1`, `2.5` y `"6"` (D5).
  - `test_r12_modificar_plazo_no_cambia_vencimientos_existentes`.

- [x] T6 — R10, R11 y R12: modificar un plazo. RED: 12 de 13 tests fallaban, la ruta no existía (405). `test_r12_modificar_plazo_no_cambia_vencimientos_existentes` pasaba antes de tiempo, porque la modificación no se podía hacer; desde T6 pasa porque el vencimiento queda guardado en el ticket (D4). GREEN: 117 passed. Se sumaron `test_r10_modificar_dos_veces_deja_el_ultimo` y los casos `null` y `true` en las horas inválidas.

## T7 — Trazabilidad, cobertura y PR

- **Descripción.** Tabla criterio, test, implementación y estado. Medir cobertura. Escribir `pr.md`. Actualizar la sección 6 del spec con los tests. Anotar en MDA-1 el cambio de la prioridad obligatoria.
- **Criterios R<n>.** R1 a R13.
- **Dependencias.** T1 a T6.
- **Estimación.** 1 h.
- **Crítica.** No.
- **Casos de prueba.** No aplica. Verificación: la suite completa en verde y la tabla con todos los criterios cubiertos.

- [x] T7 — Trazabilidad, cobertura y PR. 117 passed, cobertura 100%. Ver [pr.md](pr.md).
