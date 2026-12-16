# Tareas — MDA-3 Cerrar tickets

Sigue [plan.md](plan.md) y [spec.md](spec.md). Cada tarea sigue el ciclo: test en RED, implementación mínima en GREEN, suite completa, marcar la tarea y un commit propio con formato `MDA-3 Tn: descripción` en la rama `Curso-IA-Agus`.

Estimaciones en horas, de referencia.

## T1 — Base: lista de motivos y formato del ticket

- **Descripción.** Leer la lista de motivos de `MESA_DE_AYUDA_MOTIVOS_CIERRE` (D1) y agregarla a `.env.example` y `docker-compose.yml`. Crear la tabla `cierres`. El ticket pasa a devolver `estado` y `cierre`: `"abierto"` y `null` en un ticket sin cerrar (D4).
- **Criterios R<n>.** R9 (parcial: ticket abierto).
- **Dependencias.** MDA-2.
- **Estimación.** 1,5 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_config_lee_la_lista_de_motivos_del_entorno`: `resuelto, duplicado` se lee como `["resuelto", "duplicado"]`.
  - `test_config_sin_motivos_devuelve_lista_vacia`.
  - `test_r9_ticket_nuevo_esta_abierto_y_sin_cierre`.

- [x] T1 — Base: lista de motivos y formato del ticket. RED: faltaban `motivos_cierre` en la configuración y `estado` y `cierre` en el ticket. GREEN: 54 passed.

## T2 — R1, R2 y R9: cerrar un ticket

- **Descripción.** `POST /tickets/{id}/cierre` cierra un ticket respondido con un motivo de la lista y un comentario opcional, y guarda la fecha y hora. Devuelve 200 con el ticket (D7). Comentario en blanco → `null` (D3).
- **Criterios R<n>.** R1, R2, R9.
- **Dependencias.** T1.
- **Estimación.** 2 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r1_cierra_ticket_respondido_con_motivo_de_la_lista`: 200, `estado` es `"cerrado"` y `cierre.motivo` es el pedido.
  - `test_r1_cierre_guarda_el_comentario`.
  - `test_r1_comentario_en_blanco_se_guarda_como_null`: D3.
  - `test_r2_cierre_registra_fecha_y_hora`: `cierre.cerrado_en` es la hora del reloj de prueba.
  - `test_r9_obtener_devuelve_estado_y_cierre`: `GET /tickets/{id}` devuelve lo mismo después de cerrar.

- [x] T2 — R1, R2 y R9: cerrar un ticket. RED: 404, la ruta no existía. GREEN: 59 passed. Los rechazos quedan para T3 y T4.

## T3 — R3, R5 y R6: rechazos del cierre

- **Descripción.** Ticket inexistente → 404. Motivo faltante o fuera de la lista, o comentario de más de 2000 caracteres → 422. Ticket sin respuesta → 409. Ninguno modifica el ticket. Orden de controles según D6.
- **Criterios R<n>.** R3, R5, R6.
- **Dependencias.** T2.
- **Estimación.** 1,5 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r3_cerrar_sin_respuesta_devuelve_409_sin_cambios`.
  - `test_r5_cerrar_ticket_inexistente_devuelve_404`.
  - `test_r6_cerrar_sin_motivo_devuelve_422_sin_cambios`.
  - `test_r6_motivo_fuera_de_la_lista_devuelve_422_sin_cambios`.
  - `test_r6_motivo_con_otras_mayusculas_devuelve_422`: D2.
  - `test_r1_comentario_demasiado_largo_devuelve_422_sin_cambios`: D3.

- [x] T3 — R3, R5 y R6: rechazos del cierre. RED: 5 de 8 tests fallaban; el cierre se aceptaba sin respuesta, con cualquier motivo y con cualquier largo de comentario. `test_r5_cerrar_ticket_inexistente_devuelve_404`, `test_r6_cerrar_sin_motivo_devuelve_422_sin_cambios` y `test_r1_comentario_de_2000_caracteres_se_acepta` pasaban desde T2. GREEN: 67 passed. Se sumaron `test_r6_motivo_invalido_gana_sobre_ticket_sin_respuesta` (D6) y `test_r1_comentario_de_2000_caracteres_se_acepta` (D3).

## T4 — R4: no se cierra dos veces

- **Descripción.** Cerrar un ticket ya cerrado → 409 sin cambiar el cierre original, también si la base detecta el cierre duplicado (D8).
- **Criterios R<n>.** R4.
- **Dependencias.** T2.
- **Estimación.** 1 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r4_cerrar_ticket_cerrado_devuelve_409_sin_cambios`: el motivo y la hora siguen siendo los del primer cierre.
  - `test_r4_cierres_simultaneos_devuelven_409`: D8, con un repositorio que simula la carrera, igual que en MDA-2.

- [x] T4 — R4: no se cierra dos veces. RED: el segundo cierre daba un error de la base (IntegrityError). GREEN: 69 passed.

## T5 — R7: no se edita la respuesta de un ticket cerrado

- **Descripción.** `PUT /tickets/{id}/respuesta` sobre un ticket cerrado → 409, sin cambiar la respuesta ni la hora de edición. Resuelve el pendiente de MDA-2 R12.
- **Criterios R<n>.** R7.
- **Dependencias.** T2.
- **Estimación.** 1 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r7_editar_respuesta_de_ticket_cerrado_devuelve_409_sin_cambios`.
  - `test_r7_se_puede_editar_antes_de_cerrar`: la edición previa al cierre sigue funcionando.

- [x] T5 — R7: no se edita la respuesta de un ticket cerrado. RED: la edición de un ticket cerrado se aceptaba con 200. `test_r7_se_puede_editar_antes_de_cerrar` pasaba desde MDA-2, como estaba previsto. GREEN: 71 passed.

## T6 — R8 y reglas de MDA-2 sobre un ticket cerrado

- **Descripción.** `DELETE /tickets/{id}/cierre` se rechaza con 405 y el ticket sigue cerrado. Se confirma que un ticket cerrado no se puede reasignar ni volver a responder.
- **Criterios R<n>.** R8. Además MDA-2 R4 y R9 sobre un ticket cerrado.
- **Dependencias.** T2.
- **Estimación.** 0,5 h.
- **Crítica.** No.
- **Casos de prueba.**
  - `test_r8_reabrir_devuelve_405_y_sigue_cerrado`.
  - `test_ticket_cerrado_no_se_puede_reasignar`: 409.
  - `test_ticket_cerrado_no_se_puede_volver_a_responder`: 409.
- **Nota.** Probablemente sean tests de caracterización: la ruta de cierre existe desde T2 sin `DELETE`, y las reglas de MDA-2 ya rechazan reasignar y responder un ticket con respuesta. Si no hay RED, se registra como en T3 y T8 de MDA-2.

- [x] T6 — R8 y reglas de MDA-2 sobre un ticket cerrado. **Nota:** tests de caracterización, como estaba previsto. Pasan sin código nuevo: desde T2 la ruta `/tickets/{id}/cierre` existe sin `DELETE` y FastAPI responde 405, y un ticket cerrado siempre tiene respuesta, así que MDA-2 ya rechaza reasignarlo (R4) y volver a responderlo (R9). Por eso no hubo RED demostrable. GREEN: 74 passed.

## T7 — Trazabilidad, cobertura y PR

- **Descripción.** Tabla criterio, test, implementación y estado. Medir cobertura. Escribir `pr.md`. Actualizar la sección 6 del spec con los tests. Actualizar en MDA-2 la referencia al pendiente de R12 tras el cierre.
- **Criterios R<n>.** R1 a R9.
- **Dependencias.** T1 a T6.
- **Estimación.** 1 h.
- **Crítica.** No.
- **Casos de prueba.** No aplica. Verificación: la suite completa en verde y la tabla con todos los criterios cubiertos.

- [x] T7 — Trazabilidad, cobertura y PR. 74 passed, cobertura 100%. Ver [pr.md](pr.md).
