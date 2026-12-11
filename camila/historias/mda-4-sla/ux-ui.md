# MDA-4 desde UX y UI

Notas de Cami sobre cómo se ve el SLA. El [spec](spec.md) describe el comportamiento; estas notas, la experiencia.

## Para quién y para qué

| Persona | Qué necesita | Qué le preocupa |
|---|---|---|
| Soporte | Saber qué atender primero | Enterarse tarde de que algo venció |
| Admin | Repartir según urgencia | Que un ticket urgente quede sin asignar |
| Operaciones | Saber si se cumple lo prometido | Números que no se pueden explicar |

## Cómo se muestra el tiempo

- **Tiempo restante en palabras, no solo la fecha:** "Vence en 45 min" o "Venció hace 2 h". La fecha exacta va en un tooltip y en el detalle.
- **Dos líneas, una por SLA:** "1ª respuesta: vence en 45 min" y "Resolución: vence en 3 h 45 min".
- **El estado con texto e ícono, no solo color** (WCAG 1.4.1):
  - "⏱ En curso"
  - "⚠ Por vencer", cuando queda menos del 25 % del plazo (propuesta de interfaz, no es un estado del spec)
  - "✓ Cumplido"
  - "✕ Incumplido"
- **El color no se mezcla con la prioridad.** La prioridad usa el sello del ticket; el SLA usa la línea de tiempo.

## Ordenar el trabajo

En la bandeja, una opción de orden: **"Vence antes"**. Para trabajar sirve más que "más reciente primero", que es mejor para buscar (ya lo marqué en las notas de MDA-2).

## Textos sugeridos

| Situación | Texto |
|---|---|
| En curso | "1ª respuesta: vence en 45 min" |
| Cumplido | "1ª respuesta a tiempo (a los 32 min)" |
| Incumplido | "1ª respuesta tarde: venció hace 2 h" |
| Ticket reabierto | "El plazo de resolución sigue contando desde que se creó el ticket." |

## Accesibilidad

- No se usan contadores que cambian cada segundo: el lector de pantalla no puede seguirlos. Se actualiza cada minuto y no se anuncia cada cambio.
- "Por vencer" se anuncia una sola vez, con aria-live polite.

## Riesgos de experiencia

- **Ansiedad por el reloj.** Si todo está en rojo, nada es urgente. Por eso solo se resalta lo que está por vencer.
- **El tiempo corrido castiga los fines de semana.** Un ticket de prioridad baja creado un viernes a la noche vence el miércoles siguiente, aunque nadie trabaje el fin de semana. Conviene explicárselo a soporte; si molesta, el horario hábil va en otra historia.
