# PR — MDA-4b Usuarios, roles y permisos

**Rama:** `Curso-IA-Agus` → `main`.
**Estado:** listo para revisión humana. Los commits están solo en `Curso-IA-Agus`. No se hizo merge.
**Historia agregada:** no figura en el README ni en el backlog. **Hay que acordarla con el grupo** antes de aprobar este PR.

## Resumen

Agrega usuarios con contraseña, inicio de sesión y dos roles:
- **Sesión (R1 a R4):** se inicia sesión con usuario y contraseña, y la sesión dura 12 horas. Toda la API, salvo el inicio de sesión, rechaza los pedidos sin sesión válida. Un usuario desactivado pierde sus sesiones al instante.
- **Permisos (R5 a R7):** soporte opera los tickets y consulta los plazos. Operaciones, además, modifica plazos y gestiona usuarios.
- **Gestión de usuarios (R8 a R15):** operaciones da de alta usuarios con nombre único, contraseña de al menos 12 caracteres y rol. Las contraseñas se guardan cifradas y nunca se devuelven. Los usuarios se desactivan, no se borran, y nunca queda el sistema sin un usuario de operaciones activo.
- **Primer usuario (R16):** al instalar, se crea el primer usuario de operaciones desde la configuración.

Decisiones de negocio del 2026-12-16. Decisiones técnicas D1 a D10 en [plan.md](plan.md). Sin dependencias nuevas.

## Trazabilidad

Historia MDA-4b → Criterio R<n> → Test → Implementación → Commit → PR.

| Criterio | Tests | Implementación | Estado |
|---|---|---|---|
| R1 Iniciar sesión, 12 horas | `test_r1_iniciar_sesion_devuelve_token_que_vence_en_12_horas`, `test_r1_cada_inicio_de_sesion_da_un_token_distinto` | `routes_usuarios.iniciar_sesion`, `usuarios.UsuarioService.iniciar_sesion`, `seguridad.nuevo_token`, tabla `sesiones` (D2, D7, D10) | Cumplido |
| R2 Rechazo sin decir qué falló | `test_r2_usuario_inexistente_devuelve_401`, `test_r2_contrasena_incorrecta_devuelve_401_con_el_mismo_mensaje`, `test_r2_usuario_desactivado_no_inicia_sesion`, `test_r2_sin_datos_devuelve_422` | `service.CredencialesInvalidas`, contraseña de relleno para usuarios inexistentes | Cumplido |
| R3 Toda la API pide sesión | `test_r3_todas_las_rutas_sin_sesion_devuelven_401`, `test_r3_token_invalido_devuelve_401`, `test_r3_sesion_vencida_devuelve_401`, `test_r3_sesion_justo_antes_de_vencer_es_valida`, `test_r3_crear_sin_sesion_no_crea_el_ticket` | `permisos.usuario_actual`, `usuarios.UsuarioService.usuario_de_sesion` (D3) | Cumplido |
| R4 Sesión de usuario desactivado | `test_r4_sesion_abierta_de_usuario_desactivado_devuelve_401` | `usuarios.UsuarioService.usuario_de_sesion` comprueba `activo` (D3) | Cumplido |
| R5 Permisos de soporte | `test_r5_soporte_opera_un_ticket_completo`, `test_r5_soporte_consulta_los_plazos` | `routes.router` con sesión | Cumplido. Tests de caracterización |
| R6 Soporte no modifica plazos ni gestiona usuarios | `test_r6_soporte_no_modifica_plazos_403_sin_cambios`, `test_r6_soporte_no_gestiona_usuarios_403`, `test_r12_soporte_no_desactiva_usuarios_403` | `permisos.solo_operaciones`, `service.PermisoDenegado` | Cumplido |
| R7 Permisos de operaciones | `test_r7_operaciones_modifica_plazos`, `test_r7_operaciones_opera_tickets` | `permisos.solo_operaciones` | Cumplido |
| R8 Alta de usuario | `test_r8_alta_de_usuario_de_soporte`, `test_r8_alta_de_usuario_de_operaciones` | `routes_usuarios.crear_usuario`, `usuarios.UsuarioService.crear` | Cumplido |
| R9 Nombre repetido | `test_r9_nombre_repetido_devuelve_409_sin_cambios` | `repository.UsuarioDuplicado` (clave de la tabla `usuarios`) | Cumplido |
| R10 Datos inválidos | `test_r10_datos_invalidos_devuelven_422_y_no_crean` (9 casos), `test_r10_contrasena_de_12_caracteres_se_acepta` | `schemas.UsuarioCreate` (D5) | Cumplido |
| R11 Contraseñas no recuperables ni devueltas | `test_r11_la_contrasena_se_guarda_cifrada`, `test_r11_misma_contrasena_da_cifrados_distintos`, `test_r11_ninguna_respuesta_contiene_la_contrasena_ni_su_hash` | `seguridad.cifrar_contrasena` (scrypt con sal, D1), `schemas.Usuario` sin contraseña | Cumplido |
| R12 Desactivar | `test_r12_desactivar_conserva_el_usuario_desactivado`, `test_r12_desactivar_usuario_ya_desactivado_devuelve_409`, `test_r12_desactivar_usuario_inexistente_devuelve_404` | `routes_usuarios.desactivar_usuario`, `usuarios.UsuarioService.desactivar` | Cumplido |
| R13 Último de operaciones | `test_r13_no_desactiva_al_ultimo_de_operaciones_409`, `test_r13_desactiva_un_operaciones_si_queda_otro`, `test_r13_un_operaciones_desactivado_no_cuenta_como_activo` | `usuarios.UsuarioService.desactivar`, `repository.SqlUsuarioRepository.contar_activos` | Cumplido |
| R14 No borrar | `test_r14_borrar_usuario_devuelve_405_y_lo_conserva` | La ruta `/usuarios/{usuario}` no acepta `DELETE` | Cumplido. Test de caracterización |
| R15 Consultar usuarios | `test_r15_listar_usuarios`, `test_r15_obtener_un_usuario`, `test_r15_obtener_usuario_inexistente_devuelve_404` | `routes_usuarios.listar_usuarios`, `routes_usuarios.obtener_usuario` | Cumplido |
| R16 Primer usuario | `test_r16_crea_el_primer_usuario_de_operaciones`, `test_r16_no_duplica_el_primer_usuario_al_reiniciar`, `test_r16_con_usuarios_ya_no_necesita_las_variables`, `test_r16_sin_usuarios_ni_variables_no_arranca`, `test_r16_contrasena_inicial_corta_no_arranca`, `test_r16_nombre_inicial_invalido_no_arranca` | `usuarios.UsuarioService.asegurar_primer_usuario` (D4) | Cumplido |

Tests de base, sin criterio: `test_config_horas_de_sesion_por_defecto_son_12` y `test_config_lee_horas_de_sesion_del_entorno`.

## Commits

| Tarea | Commit | Mensaje |
|---|---|---|
| Spec | `e0abf95`, `a61640f` | MDA-4b: spec usuarios, roles y permisos; redacción del origen |
| Plan | `e8a2249` | MDA-4b: decisiones confirmadas, plan y tareas |
| T1 | `5e23c16` | MDA-4b T1: usuarios, contraseñas cifradas y primer usuario |
| T2 | `0570117` | MDA-4b T2: R1 y R2 iniciar sesión |
| T3 | `8f526f2` | MDA-4b T3: R3 toda la API pide sesión |
| T4 | `d00ad18` | MDA-4b T4: R5, R6 y R7 permisos por rol |
| T5 | `76f3573` | MDA-4b T5: R8 a R11 y R15 alta y consulta de usuarios |
| T6 | `d892a0f` | MDA-4b T6: R4, R12, R13 y R14 desactivar, no borrar |
| T7 | commit `MDA-4b T7` en `Curso-IA-Agus` | MDA-4b T7: trazabilidad, cobertura y texto del PR |

## API nueva o modificada

| Operación | Ruta | Rol | Éxito | Rechazos |
|---|---|---|---|---|
| Iniciar sesión | `POST /sesiones` `{"usuario": "…", "contrasena": "…"}` | Ninguno | 201 con `token`, `vence_en`, `usuario`, `rol` | 401 datos incorrectos o usuario desactivado; 422 faltan datos |
| Todas las rutas anteriores | Encabezado `Authorization: Bearer <token>` | Soporte u operaciones | Igual que antes | Suman 401 sin sesión válida |
| Modificar un plazo | `PUT /configuracion/plazos/{prioridad}` | Operaciones | 200 | Suma 403 para soporte |
| Dar de alta | `POST /usuarios` `{"usuario": "…", "contrasena": "…", "rol": "soporte"}` | Operaciones | 201 | 409 nombre repetido; 422 datos inválidos |
| Listar | `GET /usuarios` | Operaciones | 200 | — |
| Obtener | `GET /usuarios/{usuario}` | Operaciones | 200 | 404 |
| Desactivar | `POST /usuarios/{usuario}/desactivacion` | Operaciones | 200 | 404; 409 ya desactivado o último de operaciones |
| Borrar | `DELETE /usuarios/{usuario}` | — | — | 405 siempre |

## Cambios que afectan historias anteriores

- **Toda la API pide sesión.** Cualquier cliente de MDA-1 a MDA-4 tiene que iniciar sesión y mandar el token.
- **Configuración nueva obligatoria para instalar:** `MESA_DE_AYUDA_ADMIN_USUARIO` y `MESA_DE_AYUDA_ADMIN_CONTRASENA`. Sin ellas, con la base vacía, la API no arranca.
- **Tests adaptados:**
  - 7 archivos de tests de MDA-1 y MDA-4 inician sesión con `con_sesion`;
  - el fixture `cliente` inicia sesión como operaciones (D9).
  Ninguna regla anterior cambió.
- **Riesgo resuelto:** el riesgo 2 del [PR de MDA-4](../004-sla-por-prioridad/pr.md), "cualquiera puede modificar los plazos", queda resuelto.

## Desviaciones respecto del plan

- **Recorrido de rutas.** Usa el esquema OpenAPI de la app, porque esta versión de FastAPI agrupa las rutas incluidas y no se pueden recorrer directamente. Se comprobó que el test falla si se quita la protección.
- **`test_r6_soporte_no_gestiona_usuarios_403` pasó de T4 a T5,** porque en T4 las rutas de usuarios todavía no existían.
- **Tests que pasaron antes de su tarea:**
  - en T4, los de R5 y R7, porque desde T3 toda sesión válida operaba tickets;
  - en T5 y T6, los de 404 y 405, que se explican en [tasks.md](tasks.md).
- **Tests agregados** a los del plan:
  - nombre inicial inválido;
  - sal aleatoria;
  - alta de operaciones;
  - obtener un usuario;
  - operaciones desactivado que no cuenta;
  - soporte que no desactiva;
  - horas de sesión desde el entorno.
- **Contraseña de relleno.** Con un usuario inexistente, el inicio de sesión verifica igual una contraseña de relleno. Así tarda lo mismo y no revela qué usuarios existen.

## Tests ejecutados

- Comando: `pytest` (Python 3.12.10).
- Resultado: **171 passed**, 0 failed. Incluye los 117 tests de MDA-1 a MDA-4, adaptados.
- Duración: unos 75 segundos. Antes eran unos 25. La diferencia es el cifrado de contraseñas, que es lento a propósito.
- La advertencia de deprecación de `httpx` en el `TestClient` de Starlette ya estaba antes.
- Los tests corren sobre SQLite. **No se probó contra PostgreSQL real**: la máquina de desarrollo no tiene Docker.

## Cobertura

`pytest --cov=mesa_de_ayuda`: **100%** (554 statements, 0 missed).

## Calidad y seguridad

- Linter y chequeo de tipos: no ejecutados. La constitución no los define.
- Sin secretos en el repositorio:
  - las contraseñas de los tests son sintéticas;
  - `.env.example` trae un valor de ejemplo para reemplazar.
- Contraseñas con scrypt y sal por usuario, comparadas en tiempo constante.
- Tokens aleatorios de 32 bytes. En la base se guarda solo su hash.

## Riesgos pendientes

1. **Sin prueba contra PostgreSQL real.** En especial el campo booleano `activo` y las horas con zona horaria de las sesiones.
2. **Sin HTTPS ni límite de intentos de inicio de sesión** (plan, sección C.4). No exponer la API fuera de una red interna hasta resolverlo.
3. **Desactivaciones simultáneas.** Si dos pedidos desactivan a la vez a los dos últimos usuarios de operaciones, en PostgreSQL podrían pasar los dos. Es poco probable, pero conviene revisarlo.
4. **Sesiones vencidas** quedan guardadas en la base. Limpiarlas es mantenimiento pendiente.
5. **Historia fuera del backlog.** Si el grupo no la acepta, hay que revertir estos commits; los de MDA-5 en adelante se construirían sobre ellos.

## Revisión solicitada

- Acordar con el grupo que se agrega esta historia.
- Revisar las decisiones técnicas D1 a D10 del [plan](plan.md), tomadas como propuestas.
- Probar `docker compose up` con PostgreSQL real: instalar con el primer usuario, iniciar sesión, dar de alta un usuario de soporte y comprobar que no puede modificar plazos.
- Revisar MDA-1 a MDA-4 antes, porque esta historia depende de ellas.
