# Tareas — MDA-5 Escalar de nivel

Sigue [plan.md](plan.md) y [spec.md](spec.md). Cada tarea sigue el ciclo: test en RED, implementación mínima en GREEN, suite completa, marcar la tarea y un commit propio con formato `MDA-5 Tn: descripción` en la rama `Curso-IA-Agus`.

Estimaciones en horas, de referencia.

## T1 — Base: nivel inicial y formato del ticket

- **Descripción.** Crear la tabla `escalamientos`. El ticket pasa a devolver `nivel` y `escalamientos`: 1 y `[]` en un ticket sin escalar, también en los anteriores a MDA-5 (D1).
- **Criterios R<n>.** R1, R9 (parcial: ticket sin escalar).
- **Dependencias.** MDA-4b.
- **Estimación.** 1 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r1_ticket_nuevo_esta_en_nivel_1`.
  - `test_r9_ticket_nuevo_no_tiene_escalamientos`.
  - `test_r1_ticket_anterior_a_mda5_esta_en_nivel_1`: D1.

- [x] T1 — Base: nivel inicial y formato del ticket.

## T2 — R2, R3 y R9: subir y bajar de nivel con historial

- **Descripción.** `POST /tickets/{id}/escalamiento` cambia el nivel al inmediato superior o inferior y guarda el escalamiento con nivel anterior, nivel nuevo, motivo, fecha y hora y usuario de la sesión. Devuelve 200 con el ticket (D6).
- **Criterios R<n>.** R2, R3, R9.
- **Dependencias.** T1.
- **Estimación.** 2 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r2_sube_de_nivel_1_a_2`.
  - `test_r2_sube_hasta_nivel_3_y_baja_a_2`.
  - `test_r3_historial_guarda_niveles_motivo_hora_y_usuario`.
  - `test_r3_historial_conserva_el_orden`.
  - `test_r9_obtener_devuelve_nivel_e_historial`: también en `GET /tickets`.

- [x] T2 — R2, R3 y R9: subir y bajar de nivel con historial.

## T3 — R4, R6 y R7: rechazos por datos y niveles

- **Descripción.** Ticket inexistente → 404. Nivel fuera de 1 a 3 o no entero, motivo faltante, vacío o de más de 2000 caracteres → 422. Nivel no contiguo o igual al actual → 409. Ninguno modifica el ticket.
- **Criterios R<n>.** R4, R6, R7.
- **Dependencias.** T2.
- **Estimación.** 1,5 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r4_saltar_de_1_a_3_devuelve_409_sin_cambios`.
  - `test_r4_bajar_de_nivel_1_devuelve_422`: nivel 0.
  - `test_r4_subir_de_nivel_3_devuelve_422`: nivel 4.
  - `test_r4_mismo_nivel_devuelve_409`.
  - `test_r4_nivel_no_entero_devuelve_422`: `"2"`, `2.5`, `null`.
  - `test_r6_escalar_ticket_inexistente_devuelve_404`.
  - `test_r7_sin_motivo_devuelve_422_sin_cambios`: faltante, vacío y de solo espacios.
  - `test_r7_motivo_demasiado_largo_devuelve_422`: D4.

- [x] T3 — R4, R6 y R7: rechazos por datos y niveles.

## T4 — R5: no escalar después de responder

- **Descripción.** Escalar un ticket con respuesta o cerrado → 409 sin cambios. Dos escalamientos simultáneos desde el mismo nivel: el segundo → 409 (D7).
- **Criterios R<n>.** R5, R2 (carrera).
- **Dependencias.** T2.
- **Estimación.** 1 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r5_escalar_ticket_respondido_devuelve_409_sin_cambios`.
  - `test_r5_escalar_ticket_cerrado_devuelve_409`.
  - `test_r2_escalamientos_simultaneos_devuelven_409`: con un repositorio que simula la carrera.

- [x] T4 — R5: no escalar después de responder.

## T5 — R8: efectos y permisos

- **Descripción.** Escalar no cambia responsable, prioridad ni vencimiento. Soporte puede escalar. Sin sesión → 401.
- **Criterios R<n>.** R8, R2 (soporte).
- **Dependencias.** T2.
- **Estimación.** 0,5 h.
- **Crítica.** No.
- **Casos de prueba.**
  - `test_r8_escalar_mantiene_responsable_prioridad_y_vencimiento`.
  - `test_r2_soporte_puede_escalar`: el historial guarda al usuario de soporte.
- **Nota.** Probablemente sean tests de caracterización: T2 no toca esos datos, y el recorrido de rutas de MDA-4b ya exige sesión en la ruta nueva. Si no hay RED, se registra.

- [ ] T5 — R8: efectos y permisos.

## T6 — Trazabilidad, cobertura y PR

- **Descripción.** Tabla criterio, test, implementación y estado. Medir cobertura. Escribir `pr.md`. Actualizar la sección 6 del spec con los tests.
- **Criterios R<n>.** R1 a R9.
- **Dependencias.** T1 a T5.
- **Estimación.** 1 h.
- **Crítica.** No.
- **Casos de prueba.** No aplica. Verificación: la suite completa en verde y la tabla con todos los criterios cubiertos.

- [ ] T6 — Trazabilidad, cobertura y PR.
