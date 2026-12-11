# MDA-3 desde UX y UI

Notas de Cami sobre cómo se usa y cómo se ve finalizar y reabrir. El [spec](spec.md) describe el comportamiento; estas notas, la experiencia.

## Para quién y para qué

| Persona | Qué necesita | Qué le preocupa |
|---|---|---|
| Persona asignada | Cerrar lo resuelto y contarle al cliente cómo quedó | Cerrar por error |
| Admin | Cerrar lo que quedó colgado y reabrir si el problema vuelve | Perder el historial al reabrir |
| Operaciones | Ver qué se resolvió y cómo | Tickets cerrados sin explicación |

## Flujo: finalizar

1. En el detalle del ticket, botón secundario **"Finalizar ticket"**, separado de "Enviar respuesta" para no confundirlos.
2. Se abre un panel con el campo **"Resolución para el cliente"** y un texto de ayuda: "Contale qué hiciste y cómo quedó".
3. El botón **"Finalizar"** se activa cuando hay texto.
4. Al confirmar, el chip pasa a **■ Finalizado** y la resolución queda arriba de todo en el detalle, destacada.

## Flujo: reabrir (solo admin)

- En un ticket finalizado, el admin ve **"Reabrir"**. Pide un motivo: "¿Por qué se reabre?".
- Al confirmar: vuelve a **◐ Asignado** con la misma persona, y el historial muestra "Reabierto por Laura Gómez: el cliente dice que volvió a fallar".
- Soporte no ve el botón. Si lo necesita, el texto dice: "Para reabrirlo, pedíselo a un admin".

## Textos sugeridos

| Situación | Texto |
|---|---|
| Resolución vacía (R4) | "Escribí la resolución antes de finalizar." |
| No es la persona asignada ni admin (R3) | "Solo {persona asignada} o un admin pueden finalizar este ticket." |
| Ticket sin asignar (R5) | "Asigná el ticket antes de finalizarlo." |
| Acción sobre un finalizado (R6) | "El ticket está finalizado. Un admin lo puede reabrir." |
| Reabrir sin motivo (R9) | "Contá por qué se reabre." |

## Accesibilidad

- El panel de finalizar recibe el foco al abrirse y lo devuelve al botón al cerrarse.
- El cambio de estado se anuncia con aria-live: "Ticket T-1004 finalizado".
- El estado finalizado se distingue por texto e ícono, no solo por el color gris.

## Riesgos de experiencia

- **Cerrar sin querer.** Por eso finalizar está separado de responder y pide la resolución.
- **Finalizado no quiere decir que el cliente está conforme.** Si eso importa, es otra historia (encuestas).

Los nombres de los ejemplos son sintéticos.
