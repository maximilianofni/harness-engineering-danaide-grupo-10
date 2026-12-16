# MDA-4b — Usuarios, roles y permisos

Este spec sigue [constitution.md](../../constitution.md). Describe el comportamiento. No elige stack.

**Historia agregada.** No figura en el [README](../../README.md) ni en el [backlog](../backlog.md). Se agregó el 2026-12-16 por decisión tomada en la rama `Curso-IA-Agus`, para proteger la configuración de plazos de MDA-4. **Pendiente de acordar con el grupo.** Se implementa después de MDA-4 y antes de MDA-5.

## 1. Contexto

MDA-1 a MDA-4 no saben quién hace cada pedido: cualquiera puede operar tickets y modificar los plazos de SLA. Esta historia agrega usuarios con nombre de usuario y contraseña, inicio de sesión y dos roles con permisos distintos. Depende de MDA-1 a MDA-4.

Toda la API pide una sesión iniciada, salvo el propio inicio de sesión. Soporte opera los tickets. Operaciones hace lo mismo que soporte, y además modifica los plazos y gestiona los usuarios. El primer usuario de operaciones se crea desde la configuración al instalar el sistema. Los usuarios se desactivan, no se borran. Una sesión dura 12 horas.

La lista de responsables de MDA-2 y la auditoría de quién hizo cada acción quedan fuera de esta historia.

## 2. Historias de usuario

Como integrante de soporte u operaciones,
quiero iniciar sesión con mi usuario y contraseña,
para usar el sistema y que nadie sin usuario pueda hacerlo.

Como operaciones,
quiero ser el único rol que modifica los plazos,
para que los SLA no cambien sin control.

Como operaciones,
quiero dar de alta y desactivar usuarios con su rol,
para controlar quién usa el sistema sin perder el registro de quién lo usó.

Origen: necesidad surgida en [MDA-4](../004-sla-por-prioridad/spec.md), sección 4 y riesgo 2 del [PR de MDA-4](../004-sla-por-prioridad/pr.md). Actores: soporte (Martín) y operaciones (Sofía), según [README.md](../../README.md).

## 3. Criterios de aceptación

### Sesión

- R1. Cuando un usuario activo inicia sesión con su nombre de usuario y su contraseña correctos, el sistema deberá otorgarle una sesión válida por 12 horas.
- R2. Si se intenta iniciar sesión con un nombre de usuario inexistente, una contraseña incorrecta o un usuario desactivado, entonces el sistema deberá rechazar el inicio de sesión sin indicar cuál de los datos falló.
- R3. Si se recibe una solicitud sin sesión, con una sesión inválida o con una sesión vencida, entonces el sistema deberá rechazarla sin realizar la operación. El inicio de sesión es la única operación que no pide sesión.
- R4. Si un usuario desactivado hace una solicitud con una sesión obtenida antes de su desactivación, entonces el sistema deberá rechazarla sin realizar la operación.

### Permisos

- R5. Mientras la sesión sea de un usuario de soporte, el sistema deberá permitirle crear, obtener y listar tickets, asignarlos, responderlos, editar la respuesta, cerrarlos, cambiar su prioridad y consultar los plazos.
- R6. Si un usuario de soporte solicita modificar un plazo o gestionar usuarios, entonces el sistema deberá rechazar la solicitud sin realizar la operación.
- R7. Mientras la sesión sea de un usuario de operaciones, el sistema deberá permitirle todo lo que permite a soporte, y además modificar los plazos y gestionar usuarios.

### Gestión de usuarios

- R8. Cuando operaciones da de alta un usuario con un nombre de usuario que no existe, una contraseña de al menos 12 caracteres y un rol de la lista de roles, el sistema deberá crear ese usuario activo.
- R9. Si se solicita dar de alta un usuario con un nombre de usuario que ya existe, entonces el sistema deberá rechazar el alta sin crear ni modificar usuarios.
- R10. Si se solicita dar de alta un usuario sin nombre de usuario, con una contraseña de menos de 12 caracteres o con un rol que no está en la lista de roles, entonces el sistema deberá rechazar el alta sin crear el usuario.
- R11. El sistema deberá guardar las contraseñas de forma que no se puedan recuperar, y no deberá devolverlas en ninguna respuesta.
- R12. Cuando operaciones solicita desactivar un usuario activo, el sistema deberá marcarlo como desactivado y conservarlo.
- R13. Si se solicita desactivar al último usuario de operaciones activo, entonces el sistema deberá rechazar la desactivación sin modificar el usuario.
- R14. Si se solicita borrar un usuario, entonces el sistema deberá rechazar la solicitud.
- R15. Cuando operaciones consulta los usuarios, el sistema deberá devolver de cada uno su nombre de usuario, su rol y si está activo.

### Primer usuario

- R16. Cuando el sistema arranca y no existe ningún usuario, el sistema deberá crear un usuario de operaciones activo con el nombre de usuario y la contraseña de la configuración.

## 4. Fuera de alcance

- Registrar quién hizo cada acción. Historia de auditoría, a plantear después de esta.
- Unir la lista de responsables de MDA-2 con los usuarios de soporte. La lista sigue viniendo de la configuración.
- Reactivar un usuario desactivado o cambiarle el rol.
- Cambiar o recuperar la contraseña.
- Cerrar sesión antes de que venza.
- Bloquear un usuario tras varios intentos fallidos.
- Más roles que soporte y operaciones.
- Inicio de sesión con proveedores externos (Google, Microsoft, etc.).
- Decisiones de stack. Están en [constitution.md](../../constitution.md).

## 5. Decisiones y preguntas abiertas

### Decisiones (2026-12-16)

- Se implementa la opción de usuarios con inicio de sesión, no claves por rol.
- Los roles son soporte y operaciones. Criterios R5 a R7.
- Toda la API pide sesión, salvo el inicio de sesión. Criterio R3.
- Operaciones da de alta los usuarios y les asigna el rol. El primer usuario de operaciones se crea desde la configuración. Criterios R8 y R16.
- Los usuarios se desactivan, no se borran. Criterios R12 y R14.
- La sesión dura 12 horas, para cubrir jornadas largas. Criterio R1.
- La contraseña tiene al menos 12 caracteres, se guarda cifrada y nunca se muestra. Criterios R10 y R11.
- La lista de responsables de MDA-2 queda como está.
- Quién hizo cada acción se registra en la historia de auditoría.

- No se puede desactivar al último usuario de operaciones activo: si no, nadie podría volver a gestionar usuarios ni plazos. Criterio R13. Confirmado el 2026-12-16.
- Un usuario desactivado pierde también las sesiones que ya tenía. Criterio R4. Confirmado el 2026-12-16.
- El rechazo del inicio de sesión no dice qué dato falló, para no revelar qué nombres de usuario existen. Criterio R2. Confirmado el 2026-12-16.

### Preguntas abiertas

- Acordar con el grupo que se agrega esta historia fuera del backlog.

## 6. Trazabilidad

- Historia: MDA-4b, agregada. No tiene entrada en el README ni en Jira.
- Fase: no figura en el [backlog](../backlog.md). Se agrega cuando el grupo lo acuerde.
- Depende de: [MDA-1](../001-tickets/spec.md) a [MDA-4](../004-sla-por-prioridad/spec.md).
- Stakeholders: Martín, soporte y producto; Sofía, operaciones; según [README.md](../../README.md).
- Sesión: criterios R1 a R4.
- Permisos: criterios R5 a R7.
- Gestión de usuarios: criterios R8 a R15.
- Primer usuario: criterio R16.
- Tests: cada `R<n>` tiene al menos un test. Detalle en [pr.md](pr.md#trazabilidad).
  - R1 a R3: [tests/test_mda4b_sesion.py](../../tests/test_mda4b_sesion.py).
  - R5 a R7: [tests/test_mda4b_permisos.py](../../tests/test_mda4b_permisos.py).
  - R2, R4, R6, R8 a R15: [tests/test_mda4b_usuarios.py](../../tests/test_mda4b_usuarios.py).
  - R11 y R16: [tests/test_mda4b_t1_base.py](../../tests/test_mda4b_t1_base.py).
