# Tareas — MDA-4b Usuarios, roles y permisos

Sigue [plan.md](plan.md) y [spec.md](spec.md). Cada tarea sigue el ciclo: test en RED, implementación mínima en GREEN, suite completa, marcar la tarea y un commit propio con formato `MDA-4b Tn: descripción` en la rama `Curso-IA-Agus`.

Estimaciones en horas, de referencia.

## T1 — Base: usuarios, contraseñas cifradas y primer usuario

- **Descripción.** Tablas `usuarios` y `sesiones`. Cifrado de contraseñas con `scrypt` (D1). Leer `MESA_DE_AYUDA_ADMIN_USUARIO`, `MESA_DE_AYUDA_ADMIN_CONTRASENA` y `MESA_DE_AYUDA_HORAS_SESION` (D4, D7) y agregarlas a `.env.example`, `docker-compose.yml` y a la configuración de los tests. Crear el primer usuario de operaciones al arrancar si no hay usuarios.
- **Criterios R<n>.** R16, R11 (parcial: la contraseña se guarda cifrada).
- **Dependencias.** MDA-4.
- **Estimación.** 2 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r16_crea_el_primer_usuario_de_operaciones`.
  - `test_r16_no_duplica_el_primer_usuario_al_reiniciar`.
  - `test_r16_sin_usuarios_ni_variables_no_arranca`.
  - `test_r16_contrasena_inicial_corta_no_arranca`.
  - `test_r11_la_contrasena_se_guarda_cifrada`: en la base no figura la contraseña.
  - `test_config_horas_de_sesion_por_defecto_son_12`.

- [x] T1 — Base: usuarios, contraseñas cifradas y primer usuario. RED: no existían la tabla `usuarios`, el módulo `seguridad` ni `horas_sesion` en la configuración. GREEN: 128 passed. Se sumaron `test_r16_con_usuarios_ya_no_necesita_las_variables`, `test_r16_nombre_inicial_invalido_no_arranca`, `test_r11_misma_contrasena_da_cifrados_distintos` y `test_config_lee_horas_de_sesion_del_entorno`.

## T2 — R1 y R2: iniciar sesión

- **Descripción.** `POST /sesiones` devuelve 201 con un token y su vencimiento a 12 horas. Usuario inexistente, contraseña incorrecta o usuario desactivado → 401 con el mismo mensaje.
- **Criterios R<n>.** R1, R2.
- **Dependencias.** T1.
- **Estimación.** 1,5 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r1_iniciar_sesion_devuelve_token_que_vence_en_12_horas`.
  - `test_r2_usuario_inexistente_devuelve_401`.
  - `test_r2_contrasena_incorrecta_devuelve_401_con_el_mismo_mensaje`.

- [x] T2 — R1 y R2: iniciar sesión. RED: 404, la ruta `/sesiones` no existía. GREEN: 133 passed. Se sumaron `test_r1_cada_inicio_de_sesion_da_un_token_distinto` y `test_r2_sin_datos_devuelve_422`. Con un usuario inexistente igual se verifica una contraseña de relleno, para que la respuesta tarde lo mismo y no revele qué usuarios existen.

## T3 — R3: toda la API pide sesión

- **Descripción.** Todas las rutas, salvo `POST /sesiones`, exigen una sesión válida (D3). Sin sesión, con token inválido o vencido → 401 sin realizar la operación. Adaptar los tests de MDA-1 a MDA-4 para iniciar sesión como operaciones (D9).
- **Criterios R<n>.** R3.
- **Dependencias.** T2.
- **Estimación.** 2,5 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r3_todas_las_rutas_sin_sesion_devuelven_401`: recorre todas las rutas de la app.
  - `test_r3_token_invalido_devuelve_401`.
  - `test_r3_sesion_vencida_devuelve_401`: con el reloj de sesiones 12 horas después (D8, D10).
  - `test_r3_sesion_justo_antes_de_vencer_es_valida`.
  - `test_r3_crear_sin_sesion_no_crea_el_ticket`.

- [x] T3 — R3: toda la API pide sesión. RED: las rutas respondían sin sesión. GREEN: 138 passed. Se adaptaron 7 archivos de tests para iniciar sesión con `con_sesion` (D9); ninguna regla anterior cambió. El recorrido de rutas usa el esquema OpenAPI de la app, porque esta versión de FastAPI agrupa las rutas incluidas. Se comprobó que el test falla si se quita la protección.

## T4 — R5, R6 y R7: permisos por rol

- **Descripción.** Modificar plazos y gestionar usuarios exige el rol de operaciones; soporte recibe 403. Soporte puede todas las operaciones de tickets y consultar los plazos.
- **Criterios R<n>.** R5, R6, R7.
- **Dependencias.** T3.
- **Estimación.** 1,5 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r5_soporte_opera_un_ticket_completo`: crear, asignar, responder, editar, cambiar prioridad y cerrar.
  - `test_r5_soporte_consulta_los_plazos`.
  - `test_r6_soporte_no_modifica_plazos_403_sin_cambios`.
  - `test_r6_soporte_no_gestiona_usuarios_403`.
  - `test_r7_operaciones_modifica_plazos`.
- **Nota.** Para tener un usuario de soporte, T4 lo crea directamente en la base; el alta por la API llega en T5.

- [x] T4 — R5, R6 y R7: permisos por rol. RED: soporte podía modificar plazos. Los tests de R5 y R7 pasaban desde T3, porque toda sesión válida podía operar tickets: son de caracterización. GREEN: 143 passed. `test_r6_soporte_no_gestiona_usuarios_403` pasa a T5, porque las rutas de usuarios todavía no existen. Se sumó `test_r7_operaciones_opera_tickets`.

## T5 — R8 a R11 y R15: alta y consulta de usuarios

- **Descripción.** `POST /usuarios` crea un usuario activo (201). Nombre repetido → 409. Nombre inválido (D5), contraseña de menos de 12 caracteres o rol fuera de la lista → 422. `GET /usuarios` y `GET /usuarios/{usuario}` devuelven nombre, rol y si está activo, nunca la contraseña.
- **Criterios R<n>.** R8, R9, R10, R11, R15.
- **Dependencias.** T4.
- **Estimación.** 2 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r8_alta_de_usuario_de_soporte`: queda activo y puede iniciar sesión.
  - `test_r9_nombre_repetido_devuelve_409_sin_cambios`.
  - `test_r10_datos_invalidos_devuelven_422_y_no_crean`: sin nombre, nombre con mayúsculas o espacios, contraseña de 11 caracteres, rol inexistente.
  - `test_r10_contrasena_de_12_caracteres_se_acepta`.
  - `test_r11_ninguna_respuesta_contiene_la_contrasena_ni_su_hash`.
  - `test_r15_listar_usuarios`.
  - `test_r15_obtener_usuario_inexistente_devuelve_404`.

- [x] T5 — R8 a R11 y R15: alta y consulta de usuarios. RED: 16 de 18 tests fallaban, las rutas `/usuarios` no existían. Pasaban antes de tiempo `test_r15_obtener_usuario_inexistente_devuelve_404` (404 por ruta inexistente) y `test_r11_ninguna_respuesta_contiene_la_contrasena_ni_su_hash` (no había respuestas de usuarios); desde T5 pasan por el comportamiento real. GREEN: 161 passed. Se sumaron `test_r6_soporte_no_gestiona_usuarios_403` (pasado desde T4), `test_r8_alta_de_usuario_de_operaciones` y `test_r15_obtener_un_usuario`. El recorrido de rutas de T3 ahora incluye las de usuarios.

## T6 — R4, R12, R13 y R14: desactivar, no borrar

- **Descripción.** `POST /usuarios/{usuario}/desactivacion` marca al usuario como desactivado (200). Ya no puede iniciar sesión (R2) y sus sesiones abiertas dejan de valer (R4). Desactivar al último usuario de operaciones activo o a uno ya desactivado → 409. Usuario inexistente → 404. `DELETE /usuarios/{usuario}` → 405.
- **Criterios R<n>.** R4, R12, R13, R14, R2 (usuario desactivado).
- **Dependencias.** T5.
- **Estimación.** 2 h.
- **Crítica.** Sí.
- **Casos de prueba.**
  - `test_r12_desactivar_conserva_el_usuario_desactivado`.
  - `test_r2_usuario_desactivado_no_inicia_sesion`.
  - `test_r4_sesion_abierta_de_usuario_desactivado_devuelve_401`.
  - `test_r13_no_desactiva_al_ultimo_de_operaciones_409`.
  - `test_r13_desactiva_un_operaciones_si_queda_otro`.
  - `test_r12_desactivar_usuario_ya_desactivado_devuelve_409`.
  - `test_r12_desactivar_usuario_inexistente_devuelve_404`.
  - `test_r14_borrar_usuario_devuelve_405_y_lo_conserva`.

- [x] T6 — R4, R12, R13 y R14: desactivar, no borrar. RED: 8 de 10 tests fallaban, la ruta de desactivación no existía. Pasaban antes de tiempo `test_r12_desactivar_usuario_inexistente_devuelve_404` (404 por ruta inexistente) y `test_r14_borrar_usuario_devuelve_405_y_lo_conserva` (desde T5 la ruta `/usuarios/{usuario}` existe sin `DELETE`). R2 y R4 para usuarios desactivados ya estaban resueltos en T2 y T3 (se comprueba `activo` al iniciar sesión y en cada solicitud); sus tests fallaban solo porque no se podía desactivar. GREEN: 171 passed. Se sumaron `test_r13_un_operaciones_desactivado_no_cuenta_como_activo` y `test_r12_soporte_no_desactiva_usuarios_403`.

## T7 — Trazabilidad, cobertura y PR

- **Descripción.** Tabla criterio, test, implementación y estado. Medir cobertura. Escribir `pr.md`. Actualizar la sección 6 del spec con los tests. Anotar en MDA-4 que el riesgo de los plazos sin protección quedó resuelto.
- **Criterios R<n>.** R1 a R16.
- **Dependencias.** T1 a T6.
- **Estimación.** 1 h.
- **Crítica.** No.
- **Casos de prueba.** No aplica. Verificación: la suite completa en verde y la tabla con todos los criterios cubiertos.

- [x] T7 — Trazabilidad, cobertura y PR. 171 passed, cobertura 100%. Ver [pr.md](pr.md).
