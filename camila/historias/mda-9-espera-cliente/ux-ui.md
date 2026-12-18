# MDA-9 desde UX y UI

Notas de Cami sobre cómo se usa y cómo se ve "esperando al cliente". El [spec](spec.md) describe el comportamiento; estas notas, la experiencia.

## Para quién y para qué

| Persona | Qué necesita | Qué le preocupa |
|---|---|---|
| Persona asignada | Que la espera por el cliente no le cuente en el plazo | Olvidarse de reanudar |
| Admin | Ver qué está en espera y desde cuándo | Tickets en espera para siempre |
| Operaciones | Que el cumplimiento sea honesto | Que la pausa se use para esquivar el vencimiento |

## Flujo: poner en espera

1. En el detalle de un ticket respondido, botón **"Esperar al cliente"**, junto a Finalizar.
2. Un diálogo pregunta **"¿Qué le pediste al cliente?"**. Es el motivo, y también le sirve a quien retome el ticket.
3. Al confirmar, el ticket muestra **"⏸ Esperando al cliente · desde hace 5 min"** en lugar del plazo, y el próximo paso dice: "Cuando el cliente responda, tocá *El cliente respondió*."

## Flujo: volver a correr

- Botón principal del próximo paso: **"El cliente respondió"**. Un clic, sin diálogo: es poco riesgoso.
- Si se cumple el límite, el sistema lo reanuda solo y la línea de tiempo dice "La espera terminó por tiempo (3 días hábiles)".

## Cómo se ve en la lista

- La señal de tiempo de la fila pasa a ser **"⏸ Esperando al cliente · hace 1 día"**, sin color: no hay riesgo de vencimiento mientras está en espera.
- En "Mis tickets", los que están en espera van al final, porque no piden nada ahora.
- El admin tiene un filtro de estado "En espera" para revisarlos.

## Textos sugeridos

| Situación | Texto |
|---|---|
| Motivo vacío (R3) | "Contá qué le pediste al cliente." |
| Ticket no respondido (R2) | "Primero respondele al cliente: la espera es por algo que le pediste." |
| Escalar en espera (R7) | "El ticket está esperando al cliente. Reanudalo antes de escalarlo." |
| Espera terminada por tiempo (R9) | "Pasaron 3 días hábiles sin respuesta del cliente. El plazo volvió a correr." |

## Riesgos de experiencia

- **Olvidarse de reanudar.** Lo mitiga el límite automático (R9) y que el tiempo en espera se vea en la fila.
- **Usar la pausa para no vencer.** Lo mitigan el motivo obligatorio, la línea de tiempo y el tiempo en espera en los reportes (R11).
