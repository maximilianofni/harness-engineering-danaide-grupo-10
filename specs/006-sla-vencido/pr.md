# PR — MDA-6 SLA vencido: marcar y escalar

**Rama:** `MDA-6-sla-vencido` → `main` del fork.
**Estado:** listo para revisión humana. Cerrado con `/cerrar-fase`: el verificador marcó la casilla de MDA-6 en el backlog. **No se hizo merge**: lo hace una persona del grupo después de revisar.
**Depende de:** MDA-4, MDA-5 y MDA-4b. MDA-4b todavía hay que acordarla con el grupo.

> **Atención, quien revisa:** `main` solo tiene MDA-1. Como MDA-2 a MDA-5 y MDA-4b no tienen merge, este PR las trae también: 65 commits (MDA-1 a MDA-6, MDA-4b y el kit de gates). `/siguiente-fase` pide frenar si la fase anterior tiene una rama sin mergear; seguimos porque la clase pidió llegar a MDA-6, y lo dejamos anotado acá. Si el grupo prefiere, se puede revisar por historia siguiendo los commits `MDA-n`.

## Resumen

Une el vencimiento de MDA-4 con el escalamiento de MDA-5:
- **Marcar (R1 a R3):**
  - Un ticket que pasa su vencimiento sin respuesta queda marcado como vencido.
  - Si se responde tarde, la marca queda, también después de cerrarlo.
  - Si se responde a tiempo, nunca se marca.
- **Escalar automáticamente (R4 a R9):**
  - Un revisor arranca con la aplicación y revisa los tickets al arrancar y después cada 5 minutos. La frecuencia se configura.
  - Cada ticket vencido sin respuesta en nivel 1 o 2 sube un nivel, una sola vez, con el motivo "SLA vencido" y sin usuario.
  - En nivel 3 solo queda la marca.
  - No cambian el responsable, la prioridad ni el vencimiento.
- **Consultar (R10 a R12):**
  - Cada ticket dice si está vencido.
  - El listado muestra primero los vencidos sin respuesta, del más atrasado al menos atrasado.
  - El listado acepta el filtro `?vencido=true` o `?vencido=false`.

Decisiones de negocio del 2026-12-16, confirmadas por el grupo en la clase del 2026-12-18 (ver abajo). Decisiones técnicas D1 a D11 en [plan.md](plan.md). Sin dependencias nuevas.

## Preguntas de la clase, respondidas por el grupo

| Pregunta | Respuesta | Dónde queda |
|---|---|---|
| ¿Horas hábiles? | No. Horas corridas, sin horario de atención ni feriados, igual que el vencimiento de MDA-4. | Spec, «Confirmado por el grupo» y «Fuera de alcance» |
| ¿Y el nivel 3? | Queda marcado como vencido y no sube más. No se avisa a nadie: las notificaciones siguen fuera de alcance. | Spec, criterio R7 |

Ninguna respuesta cambia los criterios ni el código: confirman lo que ya estaba.

## Gates

Corridos en la máquina con el kit de la clase 4 (`.github/workflows/gates.yml`). En GitHub corren solos al abrir este PR.

| Gate | Resultado local | Nota |
|---|---|---|
| Trazabilidad | ✅ «MDA-6: tachada, 12 criterios con test» | Ver desvío 3. |
| Eval de los specs (umbral 70) | ✅ MDA-1, MDA-3, MDA-5 y MDA-6 con 100; MDA-2, MDA-4 y MDA-4b con 80 | MDA-6 empezó en 35: ver desvío 2. MDA-2, MDA-4 y MDA-4b pasan de 12 criterios, «conviene partir la fase». |
| Tests | ✅ 239 passed | `python -m pytest -q` |
| Lint (ruff, E, F y W sin E501) | ✅ | Encontró un import sin uso: ver desvío 4. |
| Tests del kit | ✅ 23 passed | `evals/tests`, `gates/tests` y el verificador de cierre. |
| Secretos (gitleaks) | ⏳ solo en GitHub | No hay gitleaks en la máquina. |

## Desvíos del cierre

1. **Formato del backlog.** El verificador y el gate buscan una casilla `- [ ]` con `MDA-n` en la misma línea. Nuestro backlog tiene cuatro casillas por fase sin la clave, así que el gate daba verde sin chequear nada. La línea «Criterio de finalización» de la fase 6 ahora nombra MDA-6 y enlaza el spec (paso 7 de `/siguiente-fase`). **Propuesta para el grupo:** aplicar el mismo formato a todas las fases.
2. **Eval de specs.** Las líneas de trazabilidad `- R6: [tests/...]` se leían como criterios repetidos: MDA-6 sacaba 35 (y MDA-1 y MDA-3, 55). Pasaron a `- Tests de R6: [...]` en los tres specs. **Ningún criterio cambió.** El de MDA-1 es de otro integrante del grupo: el cambio es solo de formato.
3. **Trazabilidad lee una fase de más.** La línea «Alcance» de la fase 6 dice «Depende de MDA-4 y MDA-5», y el gate la toma como una fase MDA-4. Hoy es solo un aviso; si se tacha, contaría mal.
4. **Lint.** `tests/test_mda4_plazos.py` importaba `TestClient` sin usarlo desde MDA-4b T3. Se sacó.
5. **La casilla se marca en este PR, antes del merge.** Es como funciona `/cerrar-fase`: queda en `[x]` en la rama y entra a `main` recién cuando el grupo aprueba el merge.

Historia MDA-6 → Criterio R<n> → Test → Implementación → Commit → PR.

| Criterio | Tests | Implementación | Estado |
|---|---|---|---|
| R1 Vencido sin respuesta | `test_r1_ticket_sin_respuesta_pasado_el_vencimiento_esta_vencido`, `test_r1_justo_en_el_vencimiento_no_esta_vencido`, `test_r1_cambiar_a_prioridad_con_plazo_mas_largo_quita_la_marca` | `service._esta_vencido` (D1, D2) | Cumplido |
| R2 Respondido tarde mantiene la marca | `test_r2_respondido_tarde_sigue_vencido`, `test_r2_respondido_tarde_y_cerrado_sigue_vencido` | `service._esta_vencido` compara la respuesta con el vencimiento | Cumplido |
| R3 Respondido a tiempo, sin marca | `test_r3_respondido_a_tiempo_no_queda_vencido`, `test_r3_respondido_justo_en_el_vencimiento_no_queda_vencido` | `service._esta_vencido` (D2) | Cumplido |
| R4 Escalar el vencido un nivel | `test_r4_revision_sube_un_nivel_al_ticket_vencido`, `test_r4_revision_no_escala_tickets_no_vencidos_ni_respondidos` | `service.TicketService.revisar_vencidos` (D3) | Cumplido |
| R5 Historial "SLA vencido" sin usuario | `test_r5_historial_guarda_sla_vencido_sin_usuario` | `service.MOTIVO_SLA_VENCIDO`, `revisar_vencidos` (D8, D11) | Cumplido |
| R6 Una sola vez | `test_r6_segunda_revision_no_vuelve_a_escalar`, `test_r6_bajado_por_una_persona_no_vuelve_a_subir`, `test_r6_escalado_a_mano_antes_de_vencer_escala_igual_al_vencer`, `test_r6_choque_con_escalamiento_manual_se_saltea_sin_error` | `revisar_vencidos` busca un escalamiento sin usuario y saltea `EscalamientoDuplicado` (D4, D7) | Cumplido |
| R7 Nivel 3 solo se marca | `test_r7_ticket_vencido_en_nivel_3_queda_en_3_y_vencido` | `service.NIVEL_MAXIMO` en `revisar_vencidos` | Cumplido |
| R8 Revisión cada 5 minutos, configurable | `test_config_minutos_de_revision_por_defecto_son_5`, `test_config_lee_minutos_de_revision_del_entorno`, `test_config_rechaza_minutos_de_revision_invalidos` (4 casos), `test_r8_revisor_revisa_al_arrancar_y_cada_intervalo`, `test_r8_revisor_sigue_despues_de_un_error`, `test_r8_revisor_se_detiene_al_cerrar`, `test_r8_la_aplicacion_escala_un_vencido_al_arrancar`, `test_r8_la_aplicacion_toma_el_intervalo_de_la_configuracion` | `revisor.RevisorDeVencimientos`, ciclo de vida en `app.create_app`, `config._leer_minutos` (D5, D6) | Cumplido |
| R9 Mantiene responsable, prioridad y vencimiento | `test_r9_escalar_por_vencimiento_mantiene_responsable_prioridad_y_vencimiento` | `revisar_vencidos` solo agrega un escalamiento | Cumplido |
| R10 Devolver la marca | `test_r10_ticket_nuevo_no_esta_vencido`, `test_r10_ticket_anterior_a_mda4_no_esta_vencido`, `test_r10_listar_devuelve_la_marca` | `schemas.Ticket.vencido`, `service._a_ticket` (D3) | Cumplido |
| R11 Vencidos primero | `test_r11_vencidos_sin_respuesta_primero_del_mas_atrasado`, `test_r11_mismo_vencimiento_va_primero_el_creado_antes`, `test_r11_respondidos_tarde_van_en_orden_de_creacion`, `test_r11_sin_vencidos_mantiene_el_orden_de_creacion` | `service.TicketService.list`, `service._orden_del_listado` (D9) | Cumplido |
| R12 Filtro de vencidos | `test_r12_filtrar_vencidos`, `test_r12_filtrar_no_vencidos`, `test_r12_filtro_invalido_devuelve_422` | `routes.listar_tickets`, `service.TicketService.list` (D10) | Cumplido |

## Commits

| Tarea | Commit | Mensaje |
|---|---|---|
| Spec | `8e9138c` | MDA-6: spec SLA vencido, marcar y escalar |
| Plan | `fb99bd1` | MDA-6: plan y tareas |
| T1 | `c53583c` | MDA-6 T1: base, configuracion, reloj y formato del ticket |
| T2 | `876c84a` | MDA-6 T2: R1, R2, R3 y R10 marca de vencido |
| T3 | `854f25d` | MDA-6 T3: R4, R5, R7 y R9 escalar los vencidos |
| T4 | `d5fab46` | MDA-6 T4: R6 escalar una sola vez y choque con escalamiento manual |
| T5 | `46551ef` | MDA-6 T5: R8 revisor periodico de vencidos |
| T6 | `efca410` | MDA-6 T6: R11 y R12 orden y filtro del listado |
| T7 | `627d9a8` | MDA-6 T7: trazabilidad, cobertura y texto del PR |
| Spec | `f2b22bf` | MDA-6: spec de SLA vencido con las respuestas del grupo |
| Gates | `b4daafa` | Gates: kit de la clase 4 y skills de fase |
| Gates | `07049cd` | Gates: corregir lo que encontraron lint y la eval de specs |
| Cierre | último commit de la rama | MDA-6: cerrar fase |

## API nueva o modificada

| Operación | Ruta | Rol | Éxito | Rechazos |
|---|---|---|---|---|
| Obtener | `GET /tickets/{id}` | Soporte u operaciones | Suma `vencido` | Sin cambios |
| Listar | `GET /tickets` | Soporte u operaciones | Suma `vencido`; vencidos sin respuesta primero | Sin cambios |
| Listar filtrado | `GET /tickets?vencido=true` o `?vencido=false` | Soporte u operaciones | 200 con los tickets que cumplen | 422 valor inválido |

No hay ruta para disparar la revisión: la hace el sistema solo.

## Cambios que afectan historias anteriores

- **Orden del listado (D7 de MDA-1).** Hasta ahora el listado iba siempre en orden de creación. Ahora los vencidos sin respuesta van primero. Sin vencidos, el orden es el mismo de antes. El criterio R3 de MDA-1 no fijaba un orden, así que no cambia.
- **Configuración nueva:** `MESA_DE_AYUDA_MINUTOS_REVISION_SLA`, 5 por defecto. Un valor que no sea un entero mayor que cero impide arrancar. Está en `.env.example` y `docker-compose.yml`.
- **`create_app`** suma dos parámetros para los tests: `reloj_vencimientos` e `intervalo_revision`.
- **Tests adaptados:** el `conftest` y 4 archivos de tests de MDA-4 y MDA-4b pasan `reloj_vencimientos` al armar la aplicación (D8). Si no, la hora real podía marcar como vencidos sus tickets. Ninguna regla anterior cambió.

## Desviaciones respecto del plan

- **Tests que pasaron antes de su implementación (tests de caracterización):**
  - En T2, los tres casos "no vencido": justo en el vencimiento, respondido a tiempo y respondido justo en el vencimiento. Pasaban porque en T1 la marca siempre era `false`. Después de T2 sirven de control.
  - En T4, el ticket escalado a mano antes de vencer, porque T3 ya escalaba los vencidos sin mirar los escalamientos manuales.
  - En T6, el mismo vencimiento y el listado sin vencidos, porque ya iban en orden de creación.
- **Tests agregados** a los del plan:
  - respuesta justo en el vencimiento;
  - mismo vencimiento;
  - intervalo tomado de la configuración;
  - el caso `2.5` en la configuración.

## Tests ejecutados

- Comando: `pytest` (Python 3.12.10).
- Resultado: **239 passed**, 0 failed. Son 37 tests nuevos más los 202 de MDA-1 a MDA-5.
- Los tests del revisor usan hilos y tiempos cortos. Se corrieron 5 veces seguidas sin fallas.
- Duración: unos 2 minutos y 20 segundos.
- La advertencia de deprecación de `httpx` en el `TestClient` de Starlette ya estaba antes.
- Los tests corren sobre SQLite. **No se probó contra PostgreSQL real**: la máquina de desarrollo no tiene Docker.

## Cobertura

`pytest --cov=mesa_de_ayuda`: **100%** (683 statements, 0 missed).

## Calidad y seguridad

- Lint: ruff con las reglas del gate, en verde. Chequeo de tipos: no ejecutado; la constitución no lo define.
- Sin secretos en el repositorio.
- El revisor no tiene ruta HTTP: no se puede disparar desde afuera.

## Riesgos pendientes

1. **Sin prueba contra PostgreSQL real.** En especial la tarea de fondo con conexiones a la base desde otro hilo.
2. **Respuesta simultánea con la revisión** (plan, sección C.4). Si alguien responde en el mismo instante en que el revisor escala, el ticket podría quedar escalado con respuesta. La ventana es de milisegundos.
3. **Rendimiento.** Cada revisión y cada listado leen todos los tickets y los ordenan en memoria. Alcanza para el curso. Con muchos tickets convendría filtrar y ordenar en la base.
4. **Varias copias de la aplicación.** Cada copia corre su revisor. La base evita escalamientos dobles (D7), pero las revisiones se repiten.

## Revisión solicitada

- Revisar las decisiones técnicas D1 a D11 del [plan](plan.md), tomadas como propuestas.
- Confirmar el cambio en el orden del listado de MDA-1.
- Probar `docker compose up` con PostgreSQL real, con `MESA_DE_AYUDA_MINUTOS_REVISION_SLA=1`. Crear un ticket crítico, modificar su plazo a 1 hora en la configuración y comprobar que, pasada la hora, sube a nivel 2 y aparece primero en el listado.
- Revisar MDA-1 a MDA-5 antes, porque esta historia depende de ellas.
- **Leer los tests, no solo los nombres:** los gates vinculan cada criterio con un test por su número (`test_r<n>_...`), y un `test_r3` de otra historia también cuenta. Que el test cubra el criterio lo confirma una persona.
- Decidir los desvíos 1 a 3 de «Desvíos del cierre».

🤖 Generated with [Claude Code](https://claude.com/claude-code)
