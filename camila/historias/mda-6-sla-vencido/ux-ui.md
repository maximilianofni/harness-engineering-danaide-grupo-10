# MDA-6 desde UX y UI

Notas de Cami sobre cómo se ve un ticket vencido y cómo le llega el aviso al admin. El [spec](spec.md) describe el comportamiento; estas notas, la experiencia.

## Para quién y para qué

| Persona | Qué necesita | Qué le preocupa |
|---|---|---|
| Admin | Enterarse a tiempo y decidir: escalar, reasignar o esperar | Una lista de avisos que no se termina nunca |
| Soporte | Saber qué de lo suyo ya venció | Sentirse señalado |
| Operaciones | Contar los incumplimientos | Que la marca desaparezca después de responder |

## Cómo se ve un ticket vencido

- Una **etiqueta con texto e ícono**: "✕ Venció 1ª respuesta" o "✕ Venció resolución". No se pinta toda la ficha de rojo.
- En la bandeja, un filtro **"Vencidos"**, con los que hace más tiempo vencieron primero.
- La marca no se va al responder: cambia a "✕ Venció 1ª respuesta · respondido después". Así se entiende que ya se atendió.

## El aviso al admin

- Los avisos son un **destino propio de la navegación, "Avisos", con contador**, solo para el admin. Ver la [revisión de UX](../../proyecto/diseno/revision-ux.md): es una cola de trabajo con acciones, no una notificación pasajera.
- Cada aviso dice todo lo necesario para decidir sin abrir el ticket: "T-1004 · urgente · venció 1ª respuesta · nivel 1 · Ana Pérez".
- Cada aviso tiene **acciones directas**: "Reasignar", "Escalar" y "Ver ticket". Escalar sigue siendo una decisión de una persona.

## Textos sugeridos

| Situación | Texto |
|---|---|
| Aviso de 1ª respuesta | "T-1004 venció la primera respuesta hace 5 min. Está en nivel 1, asignado a Ana Pérez." |
| Aviso en nivel 3 | "T-1009 venció la resolución. Ya está en el nivel más alto: revisalo con el equipo de nivel 3." |
| Sin avisos | "No hay tickets vencidos. Todo en plazo." |
| Soporte abre un ticket suyo vencido | "Este ticket venció su primera respuesta. Respondé o escalalo si no lo podés resolver." |

## Accesibilidad

- El contador de avisos tiene una etiqueta accesible: "3 avisos de SLA vencido".
- Un aviso nuevo se anuncia con aria-live polite, una vez, sin interrumpir lo que se está escribiendo.

## Riesgos de experiencia

- **Fatiga de avisos.** Si vencen muchos tickets, el admin deja de mirar. Agrupar por nivel o por persona puede ayudar más adelante.
- **Señalar a la persona.** El texto describe el ticket, no juzga a quien lo tiene.
- **Esperar que el sistema escale solo.** Como la propuesta no escala de forma automática, la interfaz tiene que dejar claro que el admin decide.

Los nombres de los ejemplos son sintéticos.
