# Plan de implementación — MDA-4b Usuarios, roles y permisos

Estado: propuesta revisable. Sigue [spec.md](spec.md) y [constitution.md](../../constitution.md). Parte de lo construido en MDA-1 a MDA-4.

## A. Enfoque

MDA-4b agrega usuarios, sesiones y permisos con los mismos módulos: rutas, schemas, servicio y repositorio en base de datos (PostgreSQL en ejecución, SQLite en tests). Las reglas de negocio de usuarios viven en un servicio propio (`UsuarioService`). Los permisos se controlan en las rutas, con dependencias de FastAPI que exigen una sesión válida y, cuando corresponde, el rol de operaciones.

No se agregan dependencias nuevas: las contraseñas se cifran y las sesiones se generan con la biblioteca estándar de Python.

Rutas propuestas:

| Operación | Ruta | Rol | Criterios |
|---|---|---|---|
| Iniciar sesión | `POST /sesiones` con `{"usuario": "...", "contrasena": "..."}` | Ninguno | R1, R2 |
| Toda la API de tickets y `GET /configuracion/plazos` | Rutas existentes, con `Authorization: Bearer <token>` | Soporte u operaciones | R3 a R5, R7 |
| Modificar un plazo | `PUT /configuracion/plazos/{prioridad}` | Operaciones | R6, R7 |
| Listar usuarios | `GET /usuarios` | Operaciones | R15 |
| Obtener un usuario | `GET /usuarios/{usuario}` | Operaciones | R15 |
| Dar de alta | `POST /usuarios` con `{"usuario": "...", "contrasena": "...", "rol": "soporte"}` | Operaciones | R8 a R11 |
| Desactivar | `POST /usuarios/{usuario}/desactivacion` | Operaciones | R12, R13 |
| Borrar | `DELETE /usuarios/{usuario}` no existe: se rechaza | — | R14 |

Respuesta de `POST /sesiones`:

```json
{"token": "…", "vence_en": "2026-12-17T01:00:00Z", "usuario": "sofia", "rol": "operaciones"}
```

Un usuario en las respuestas de la API (nunca incluye la contraseña):

```json
{"usuario": "martin", "rol": "soporte", "activo": true}
```

Persistencia: dos tablas nuevas, `usuarios` y `sesiones`. Las tablas anteriores no cambian, así que no hacen falta migraciones.

## B. Decisiones por defecto

Son propuestas revisables, no decisiones definitivas.

| ID | Decisión | Justificación | Alternativa descartada | Criterios cubiertos |
|---|---|---|---|---|
| D1 | Las contraseñas se guardan con `scrypt` de la biblioteca estándar, con una sal aleatoria por usuario. La comparación es de tiempo constante. | Algoritmo pensado para contraseñas, sin dependencias nuevas. | `bcrypt` o `argon2`: buenos, pero suman una dependencia. Un hash simple (SHA-256): demasiado rápido de atacar. | R11 |
| D2 | La sesión es un token aleatorio de 32 bytes (`secrets`). En la base se guarda solo su hash SHA-256, con el usuario y el vencimiento. Se envía en el encabezado `Authorization: Bearer <token>`. | Guardar la sesión en la base permite que la baja de un usuario corte sus sesiones al instante (R4). Si alguien lee la base, no obtiene tokens usables. | JWT: no se puede invalidar antes de que venza sin una lista aparte, y suma una dependencia. | R1, R3, R4 |
| D3 | En cada solicitud se comprueba que la sesión exista, no esté vencida y que su usuario siga activo. | Cumple R3 y R4 con una sola consulta. | Comprobar solo el vencimiento. | R3, R4 |
| D4 | El primer usuario de operaciones sale de `MESA_DE_AYUDA_ADMIN_USUARIO` y `MESA_DE_AYUDA_ADMIN_CONTRASENA`. Se crea solo si la tabla de usuarios está vacía. Si está vacía y faltan las variables, o la contraseña tiene menos de 12 caracteres, la API no arranca y explica por qué. `.env.example` trae valores de ejemplo para reemplazar. | Sin un primer usuario nadie podría entrar. Fallar al arrancar es más claro que arrancar sin poder usarse. | Crear un usuario con contraseña fija: sería un secreto en el repositorio. | R16 |
| D5 | El nombre de usuario tiene de 3 a 50 caracteres: minúsculas, números, punto, guion y guion bajo. Se compara exacto. | Evita usuarios que se confunden por mayúsculas o espacios. | Aceptar cualquier texto. | R8, R10 |
| D6 | Códigos de rechazo. Sin sesión, sesión inválida, vencida o de un usuario desactivado → 401. Inicio de sesión fallido → 401 con el mismo mensaje para todos los casos. Rol sin permiso → 403. Usuario inexistente → 404. Datos inválidos → 422. Nombre de usuario repetido, desactivar al último de operaciones o desactivar un usuario ya desactivado → 409. Borrar → 405. | 401 y 403 son los códigos estándar de autenticación y permisos. El resto sigue a MDA-2 a MDA-4. | Usar 404 para ocultar las rutas a quien no tiene permiso. | R2 a R4, R6, R9, R10, R13, R14 |
| D7 | La duración de la sesión entra por `MESA_DE_AYUDA_HORAS_SESION`, con 12 por defecto. | Decisión del 2026-12-16 (12 h). La constitución pide configuración por entorno. | Fijarla en el código. | R1 |
| D8 | Las sesiones usan su propio reloj reemplazable (`create_app(reloj_sesiones=...)`). | Si las sesiones usaran el reloj de los tickets, cada solicitud correría las horas de los tests de MDA-2 a MDA-4. Con un reloj propio se puede probar el vencimiento sin tocar esos tests. | Un solo reloj para todo. | R1, R3 |
| D9 | Los tests existentes usan un cliente que inicia sesión como operaciones. Los tests de MDA-1 que crean la app directamente pasan a usar ese mismo cliente. | Ajuste mínimo: las reglas de MDA-1 a MDA-4 no cambian. | Desactivar la seguridad en los tests: no probaría la API real. | R3 |
| D10 | Una sesión no se renueva sola: vence 12 horas después de iniciarse, aunque se use. | Más simple y predecible. | Renovar con cada uso. | R1 |

## C. Lo que el spec no contempla

1. **Formato del nombre de usuario.** Se resuelve con D5.
2. **Desactivar un usuario ya desactivado.** Se resuelve con D6: 409.
3. **Varias sesiones del mismo usuario.** Se permiten: por ejemplo, desde dos computadoras.
4. **Encabezados de seguridad, HTTPS y límite de intentos de inicio de sesión.** Dependen del despliegue. **Requiere consulta al grupo** antes de exponer la API fuera de una red interna.
5. **Sesiones vencidas guardadas.** Quedan en la base. Limpiarlas es mantenimiento, fuera de alcance.

## D. Validación

- **Cobertura de criterios.** Cada `R1` a `R16` tiene al menos un test con nombre `test_rN_...`. Los tests de rechazo comprueban además que no cambió nada.
- **Permisos en todas las rutas.** Un test recorre todas las rutas de la API y comprueba que sin sesión devuelven 401, salvo `POST /sesiones`. Así una ruta nueva sin protección hace fallar la suite.
- **La contraseña nunca sale.** Un test comprueba que ninguna respuesta de usuarios ni de sesiones contiene la contraseña ni su hash.
- **Suite completa.** Se ejecuta pytest completo después de cada tarea, incluidos los 117 tests de MDA-1 a MDA-4, adaptados para iniciar sesión, y debe quedar en verde.
- **Cobertura de código.** Se reporta con pytest-cov.
- **Seguridad.** Sin contraseñas reales en el repositorio: `.env.example` trae valores de ejemplo y los tests usan contraseñas sintéticas.
- **PostgreSQL real.** Queda pendiente probar con `docker compose up` en una máquina con Docker.
