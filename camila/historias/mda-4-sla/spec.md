# MDA-4 — SLA por prioridad (borrador)

Borrador de Cami para revisar con el grupo. Pasa a `specs/` cuando el equipo lo apruebe y las fases anteriores estén cerradas.

Este spec sigue mi [propuesta de constitución](../../proyecto/constitucion-propuesta.md). Describe el comportamiento. No elige stack, códigos de respuesta ni formato de error.

Historia: [MDA-4 SLA por prioridad](../../../README.md#mda-4-sla-por-prioridad). Depende de MDA-1 (prioridad), MDA-2 (primera respuesta) y [MDA-3](../mda-3-cerrar/spec.md) (finalización).

## 1. Contexto

Cada ticket tiene dos compromisos de tiempo (SLA), según su prioridad:

- **Primera respuesta:** cuánto puede tardar la primera respuesta al cliente (MDA-2).
- **Resolución:** cuánto puede tardar en quedar `finalizado` (MDA-3).

Los plazos corren desde que se crea el ticket y **solo en horario hábil**, según [MDA-10](../mda-10-horario-habil/spec.md) (cambio del 2026-12-18: antes eran en tiempo corrido). El plazo de resolución se detiene mientras se espera al cliente ([MDA-9](../mda-9-espera-cliente/spec.md)). Vienen de la configuración, para poder cambiarlos sin tocar el código. Los valores iniciales propuestos son:

| Prioridad | Primera respuesta | Resolución |
|---|---|---|
| urgente | 1 hora | 4 horas |
| alta | 4 horas | 1 día |
| media | 8 horas | 3 días |
| baja | 1 día | 5 días |

Cada SLA tiene un estado: `en curso`, `cumplido` o `incumplido`.

Esta historia calcula vencimientos y evalúa el cumplimiento. Marcar los tickets vencidos y avisar es MDA-6; los reportes son MDA-7.

Audiencia: soporte ve cuánto le queda a cada ticket; operaciones mide el cumplimiento.

## 2. Historias de usuario

Como soporte,
quiero ver cuándo vence cada ticket,
para atender primero lo que está por vencer.

Como operaciones,
quiero saber si cada ticket cumplió su SLA,
para medir cómo trabaja el equipo.

Como admin,
quiero cambiar los plazos por configuración,
para ajustarlos sin cambiar el código.

## 3. Criterios de aceptación

### Calcular vencimientos

- R1. Cuando el sistema registra un ticket, el sistema deberá calcular su vencimiento de primera respuesta sumando a la fecha y hora de creación el plazo de primera respuesta de su prioridad.
- R2. Cuando el sistema registra un ticket, el sistema deberá calcular su vencimiento de resolución sumando a la fecha y hora de creación el plazo de resolución de su prioridad.
- R3. El sistema deberá contar los plazos según el horario hábil de MDA-10.
- R4. El sistema deberá tomar los plazos de cada prioridad de la configuración.

### Evaluar el cumplimiento

- R5. Cuando se registra la primera respuesta de un ticket, el sistema deberá dejar el SLA de primera respuesta en `cumplido` si llegó hasta su vencimiento, o en `incumplido` si llegó después.
- R6. Cuando se finaliza un ticket por primera vez, el sistema deberá dejar el SLA de resolución en `cumplido` si se finalizó hasta su vencimiento, o en `incumplido` si se finalizó después.
- R7. Cuando pasa un vencimiento sin que haya ocurrido su evento, el sistema deberá dejar ese SLA en `incumplido`.
- R8. Mientras no haya ocurrido el evento de un SLA y no haya pasado su vencimiento, el sistema deberá mostrar ese SLA `en curso`.
- R9. Cuando se reabre un ticket, el sistema deberá conservar su vencimiento de resolución y el estado que ese SLA tenía.

### Consultar y configurar

- R10. Cuando se obtiene un ticket, el sistema deberá devolver también sus dos vencimientos y el estado de cada SLA.
- R11. Si a la configuración le falta el plazo de alguna prioridad, o un plazo no es mayor que cero, entonces el sistema deberá negarse a iniciar e indicar qué plazo falta o es inválido.

## 4. Fuera de alcance

- Horario hábil, feriados y zonas horarias distintas.
- Pausar el SLA (por ejemplo, mientras se espera al cliente).
- Marcar vencidos y avisar: MDA-6.
- Reportes de cumplimiento: MDA-7.
- Cambiar la prioridad de un ticket ya creado (MDA-1 no lo permite).
- Decisiones de stack: están en la constitución.

## 5. Preguntas abiertas

Respondidas por Cami (2026-12-11):

- Plazos: la escala corta de la tabla, cargada por configuración (R4).
- Tiempo: en horario hábil, según MDA-10 (R3). El 2026-12-11 había elegido tiempo corrido; lo cambié el 2026-12-18 porque con tiempo corrido los plazos vencen de noche y los fines de semana, cuando nadie trabaja.

Propuestas mías, para confirmar con el grupo:

- Reabrir no reinicia el SLA de resolución (R9): el SLA mide el pedido completo, y reiniciarlo escondería los incumplimientos.
- Escalar de nivel (MDA-5) no cambia los vencimientos.

Siguen abiertas: ninguna.

## 6. Trazabilidad

- Historia: [MDA-4 SLA por prioridad](../../../README.md#mda-4-sla-por-prioridad). El README no contiene una URL de Jira.
- Fase: MDA-4 de mi [propuesta de backlog](../../proyecto/backlog-propuesta.md). La casilla sigue en `[ ]`.
- Calcular vencimientos: R1 a R4. Evaluar el cumplimiento: R5 a R9. Consultar y configurar: R10 y R11.
- Tests: no hay. Para R3, R7 y R8 los tests necesitan poder fijar la hora actual; eso se decide en el plan.
