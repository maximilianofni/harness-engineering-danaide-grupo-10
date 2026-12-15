# Tareas — MDA-2 Asignar y responder

Sigue [plan.md](plan.md) y [spec.md](spec.md). Cada tarea sigue el ciclo: test en RED, implementación mínima en GREEN, suite completa, marcar la tarea y un commit propio con formato `MDA-2 Tn: descripción` en la rama `Curso-IA-Agus`.

Estimaciones en horas, de referencia.

## T1 — Base: lista de responsables, reloj y formato del ticket

- **Descripción.** Leer la lista de responsables de `MESA_DE_AYUDA_RESPONSABLES` (D1). Agregar un reloj UTC reemplazable en tests (D3). Crear las tablas `asignaciones` y `respuestas`. El ticket pasa a devolver `responsable`, `asignaciones` y `respuesta`, vacíos en un ticket nuevo.
- **Criterios R<n>.** R14 y R15 (parcial: ticket sin asignar ni responder).
- **Dependencias.** MDA-1.
- **Estimación.** 2 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_config_lee_la_lista_de_responsables_del_entorno`: `ana, bruno` se lee como `["ana", "bruno"]`.
  - `test_config_sin_responsables_devuelve_lista_vacia`.
  - `test_r14_ticket_nuevo_no_tiene_responsable_ni_historial`: `responsable` es `null` y `asignaciones` es `[]`.
  - `test_r15_ticket_nuevo_no_tiene_respuesta`: `respuesta` es `null`.

- [x] T1 — Base: lista de responsables, reloj y formato del ticket. RED: faltaban `responsables` en la configuración y el parámetro `reloj` en `create_app`. GREEN: 24 passed.

## T2 — R1, R2 y R14: asignar un ticket

- **Descripción.** `POST /tickets/{id}/asignacion` registra al responsable y guarda la asignación con fecha y hora. Devuelve 200 con el ticket.
- **Criterios R<n>.** R1, R2, R14.
- **Dependencias.** T1.
- **Estimación.** 2 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r1_asigna_responsable_de_la_lista`: 200 y `responsable` es el pedido.
  - `test_r2_asignacion_queda_en_historial_con_fecha_y_hora`: una entrada con el responsable y la hora del reloj de prueba.
  - `test_r14_obtener_devuelve_responsable_e_historial`: `GET /tickets/{id}` devuelve lo mismo después de asignar.

- [x] T2 — R1, R2 y R14: asignar un ticket. RED: 404, la ruta no existía. GREEN: 27 passed. Los rechazos quedan para T4.

## T3 — R3: reasignar conservando el historial

- **Descripción.** Asignar un ticket que ya tiene responsable y no tiene respuesta reemplaza al responsable actual y suma la asignación al historial, en orden.
- **Criterios R<n>.** R3.
- **Dependencias.** T2.
- **Estimación.** 1 h.
- **Crítica.** No.
- **Casos de prueba.**
  - `test_r3_reasignar_reemplaza_responsable_y_conserva_historial`: el responsable es el último y el historial tiene las dos asignaciones en orden.
  - `test_r3_reasignar_al_mismo_responsable_suma_al_historial`: D8.

- [x] T3 — R3: reasignar conservando el historial. **Nota:** tests de caracterización. Pasan sin código nuevo, porque desde T2 cada asignación se suma al historial y el responsable actual es el de la última (D4). Por eso no hubo RED demostrable. GREEN: 29 passed.

## T4 — R5 y R6: rechazos de la asignación

- **Descripción.** Ticket inexistente → 404. Responsable fuera de la lista o faltante → 422, sin cambios en el ticket.
- **Criterios R<n>.** R5, R6.
- **Dependencias.** T2.
- **Estimación.** 1 h.
- **Crítica.** No.
- **Casos de prueba.**
  - `test_r5_asignar_ticket_inexistente_devuelve_404`.
  - `test_r6_responsable_fuera_de_la_lista_devuelve_422_sin_cambios`.
  - `test_r6_asignar_sin_responsable_devuelve_422_sin_cambios`.

- [x] T4 — R5 y R6: rechazos de la asignación. RED: la asignación se aceptaba con cualquier responsable y fallaba con un ticket inexistente. GREEN: 34 passed. Se sumaron `test_r5_asignar_ticket_con_id_invalido_devuelve_404` y `test_r6_responsable_con_otras_mayusculas_devuelve_422` (D2).

## T5 — R7, R8, R10 y R11: responder un ticket

- **Descripción.** `POST /tickets/{id}/respuesta` registra la respuesta con su fecha y hora en un ticket asignado. Devuelve 201 con el ticket. Sin responsable → 409. Ticket inexistente → 404. Contenido vacío o de solo espacios → 422.
- **Criterios R<n>.** R7, R8, R10, R11, R15.
- **Dependencias.** T2.
- **Estimación.** 2 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r7_responde_ticket_asignado`: 201 y `respuesta.contenido` es el enviado, con `respondido_en` y `editado_en` en `null`.
  - `test_r8_responder_sin_responsable_devuelve_409_sin_cambios`.
  - `test_r10_responder_ticket_inexistente_devuelve_404`.
  - `test_r11_responder_sin_contenido_devuelve_422_sin_cambios`.
  - `test_r15_obtener_devuelve_la_respuesta`.

- [x] T5 — R7, R8, R10 y R11: responder un ticket. RED: 4 de 5 tests fallaban. `test_r10_responder_ticket_inexistente_devuelve_404` pasaba antes de tiempo, porque la ruta no existía y daba 404 por eso; desde T5 da 404 porque el ticket no existe. GREEN: 39 passed.

## T6 — R9 y R4: una sola respuesta y sin reasignar después

- **Descripción.** Responder un ticket que ya tiene respuesta → 409, también si la base detecta la respuesta duplicada (D10). Reasignar un ticket con respuesta → 409. Ninguno modifica el ticket.
- **Criterios R<n>.** R9, R4.
- **Dependencias.** T3, T5.
- **Estimación.** 1,5 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r9_segunda_respuesta_devuelve_409_sin_cambios`.
  - `test_r4_reasignar_ticket_con_respuesta_devuelve_409_sin_cambios`.

- [x] T6 — R9 y R4: una sola respuesta y sin reasignar después. RED: la segunda respuesta daba un error de la base (IntegrityError) y la reasignación se aceptaba. GREEN: 43 passed. Se sumaron `test_r9_la_base_rechaza_una_segunda_respuesta` y `test_r9_respuestas_simultaneas_devuelven_409` (D10).

## T7 — R12 y R15: editar la respuesta con constancia

- **Descripción.** `PUT /tickets/{id}/respuesta` reemplaza el contenido y guarda la fecha y hora de la última edición. Sin respuesta → 404 (D7). Contenido vacío → 422.
- **Criterios R<n>.** R12, R15.
- **Dependencias.** T5.
- **Estimación.** 1,5 h.
- **Crítica.** No.
- **Casos de prueba.**
  - `test_r12_editar_reemplaza_contenido_y_registra_hora`.
  - `test_r12_segunda_edicion_reemplaza_la_hora_anterior`: solo queda la última.
  - `test_r12_editar_sin_respuesta_devuelve_404`.
  - `test_r12_editar_sin_contenido_devuelve_422_sin_cambios`.
  - `test_r15_obtener_devuelve_la_hora_de_la_ultima_edicion`.

- [x] T7 — R12 y R15: editar la respuesta con constancia. RED: 405, la API no aceptaba `PUT`. GREEN: 49 passed. Se sumó `test_r12_editar_ticket_inexistente_devuelve_404`.

## T8 — R13: no se puede borrar la respuesta

- **Descripción.** `DELETE /tickets/{id}/respuesta` se rechaza con 405 y la respuesta sigue igual.
- **Criterios R<n>.** R13.
- **Dependencias.** T5.
- **Estimación.** 0,5 h.
- **Crítica.** No.
- **Casos de prueba.**
  - `test_r13_borrar_respuesta_devuelve_405_y_no_la_borra`.
- **Nota.** Probablemente sea un test de caracterización: FastAPI ya responde 405 desde T5, porque la ruta existe sin `DELETE`. Si no hay RED, se registra igual que T5 y T6 de MDA-1.

- [x] T8 — R13: no se puede borrar la respuesta. **Nota:** test de caracterización, como estaba previsto. Pasa sin código nuevo, porque desde T5 la ruta `/tickets/{id}/respuesta` existe sin `DELETE` y FastAPI responde 405. Por eso no hubo RED demostrable. GREEN: 50 passed.

## T9 — Trazabilidad, cobertura y PR

- **Descripción.** Tabla criterio, test, implementación y estado. Medir cobertura. Escribir `pr.md`. Actualizar la sección 6 del spec con los tests.
- **Criterios R<n>.** R1 a R15.
- **Dependencias.** T1 a T8.
- **Estimación.** 1 h.
- **Crítica.** No.
- **Casos de prueba.** No aplica. Verificación: la suite completa en verde y la tabla con todos los criterios cubiertos.

- [x] T9 — Trazabilidad, cobertura y PR. 51 passed, cobertura 100%. Ver [pr.md](pr.md).
