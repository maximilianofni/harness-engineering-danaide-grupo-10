# Parte 2 · Hook propio: plan y script de datos sintéticos

El prompt de la clase pide: "Antes de escribir, mostrame el plan y esperá nuestra aprobación". Primero quedó solo el plan. Con el grupo de acuerdo, escribí el Hook 1 y sus tests en [hooks/](hooks/), **dentro de mi carpeta**: no cambié `.cursor/` ni `hooks.json` del grupo.

**Resultado de los tests (2026-12-18, Python 3.12 en Windows): 18 pasan.** La primera corrida dio 2 fallas por un error real del hook: en Windows escribía su respuesta con la codificación de la consola y rompía las tildes, así que Cursor no la habría podido leer. Lo corregí en el hook (ahora lee y escribe en UTF-8), sin tocar los tests. Para correrlos: `python -m pytest -q` dentro de `hooks/`.

Leí `.cursor/hooks/comandos.py`, `contexto.py`, `spec_primero.py` y `.cursor/hooks.json` de la rama `gates`.

## Hook 1 (el principal): datos sintéticos

**La regla:** el agente no escribe datos personales reales en el repo. La constitución dice "Solamente datos sintéticos", pero hoy es solo una instrucción. Es el control más débil del checklist.

| Pregunta | Propuesta |
|---|---|
| Qué acción controla | Que el agente escriba un archivo con datos que parecen reales: emails que no sean de dominios de prueba, teléfonos, números de DNI o CUIT, números de tarjeta |
| Cuándo aplica | En toda escritura de archivo del agente, en cualquier carpeta |
| Qué debe pasar | Se niega la escritura y se le explica al agente qué encontró, para que lo cambie por un dato inventado |
| Evento | `preToolUse` con `matcher: "Write"`, el mismo que usa `spec_primero.py`, porque mira lo que el agente está por escribir |
| Respuestas | `deny` si encuentra un dato real; `allow` si no |
| Script | `.cursor/hooks/datos_sinteticos.py`, con una función `decidir(texto)` separada, como `comandos.py`, para poder testearla |
| Entrada en `hooks.json` | `{"command": "python .cursor/hooks/datos_sinteticos.py", "matcher": "Write", "timeout": 10, "failClosed": true}` |
| Falla abierto o cerrado | **Cerrado.** Es un control de protección de datos: si el script se rompe, es mejor frenar una escritura que dejar pasar un dato real |
| Lo que deja pasar | Emails de `example.com`, `example.org` y `.test` (los dominios reservados para ejemplos), y números que estén explícitamente marcados como de ejemplo |

**Casos para probarlo:**

- **Se frena:** escribir un fixture con `"email": "juan.perez@gmail.com"` o un DNI de 8 dígitos.
- **Pasa:** escribir `"email": "ana.perez@example.com"` o un spec sin datos de personas.

**Riesgo:** los falsos positivos. Un número de ticket largo puede parecer un DNI. Por eso el DNI se detecta solo cuando aparece cerca de "DNI", "documento" o "CUIT", y los tests incluyen un id de ticket que tiene que pasar.

## Hook 2 (ajuste chico): que `spec_primero` deje editar el diseño

**El problema:** `spec_primero.py` deja editar libremente `specs/`, `docs/`, `.cursor/`, `.github/` y los `.md`. Cualquier otro archivo lo frena si la rama no tiene la clave MDA-n. Mi rama, `cami-ux-prueba-curso`, no la tiene, así que el agente no podría editar `camila/proyecto/diseno/prototipo-v2.html`.

**La propuesta:** sumar a `LIBRES` las carpetas de diseño (por ejemplo `camila/`, o una `diseno/` común del grupo). Un prototipo no es código de la aplicación: es documentación de diseño, igual que un `.md`.

- Mismo evento y misma forma de fallar: **abierto**, porque es un freno de equipo, no un control de seguridad, como dice el propio script.
- **Caso que se frena:** editar `mesa_de_ayuda/routes.py` en una rama sin MDA-n.
- **Caso que pasa:** editar `camila/proyecto/diseno/prototipo-v2.html` en la misma rama.

## Lo que no pude hacer

- **No pude probarlos:** en esta computadora no hay Python, y los hooks del kit están en Python. Hay que probarlos en la máquina de alguien del grupo, con los tests de `.cursor/hooks/tests/test_hooks.py` como modelo.
- **Falta la aprobación del grupo** para escribirlos.
