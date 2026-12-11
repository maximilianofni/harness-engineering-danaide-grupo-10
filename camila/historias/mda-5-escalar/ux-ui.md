# MDA-5 desde UX y UI

Notas de Cami sobre cómo se usa y cómo se ve escalar, bajar y tomar. El [spec](spec.md) describe el comportamiento; estas notas, la experiencia.

## Para quién y para qué

| Persona | Qué necesita | Qué le preocupa |
|---|---|---|
| Soporte nivel 1 | Pasar lo que no puede resolver | Que parezca que "no sabe" |
| Soporte nivel 2 y 3 | Encontrar rápido lo que escalaron a su nivel | Recibir tickets sin contexto |
| Admin | Corregir escaladas y ver dónde se acumula el trabajo | Tickets escalados que nadie toma |

## La bandeja por nivel

- En la bandeja, una pestaña **"Para tomar"**: tickets abiertos de mi nivel. Solo aparece para soporte de nivel 2 y 3.
- Un contador en la pestaña ("Para tomar · 3") muestra que hay trabajo esperando.
- El nivel se ve en la ficha del ticket como **"N2"** con texto, junto a la prioridad, no como un color más.

## Flujo: escalar

1. En el detalle, botón **"Escalar a nivel 2"**: el texto dice a qué nivel va.
2. Pide un motivo: **"¿Qué intentaste y por qué lo escalás?"**. La pregunta está escrita para que no suene a culpa.
3. Al confirmar: "Escalado a nivel 2. Lo va a tomar alguien de ese nivel". El ticket sale de "Mis tickets".

## Flujo: tomar

- En "Para tomar", cada ticket muestra el motivo de la escalada antes de tomarlo.
- Botón **"Tomar"**. Al confirmar, pasa a "Mis tickets".
- Si dos personas intentan tomar el mismo ticket a la vez: "Bruno Díaz ya tomó este ticket".

## Flujo: bajar (solo admin)

- Botón **"Bajar a nivel 1"** en el menú de más acciones, no a la vista: es una corrección, no algo de todos los días.

## Textos sugeridos

| Situación | Texto |
|---|---|
| Escalar sin motivo (R7) | "Contá qué intentaste antes de escalar." |
| Escalar un nivel 3 (R5) | "El ticket ya está en el nivel más alto." |
| Tomar un ticket de otro nivel (R9) | "Este ticket es de nivel 3. Lo toma alguien de ese nivel." |
| Asignar a alguien de otro nivel (R10) | "Ana Pérez es de nivel 1 y el ticket es de nivel 2. Elegí a alguien de nivel 2." |

## Riesgos de experiencia

- **Escalar se siente como fallar.** El texto del botón y la pregunta del motivo tienen que ser neutros.
- **Tickets escalados que nadie toma.** Si un ticket pasa mucho tiempo en "Para tomar", el admin tiene que verlo. Se relaciona con MDA-6 y MDA-7.
- **Perder el hilo.** Quien toma un ticket tiene que ver las respuestas anteriores y el motivo de la escalada sin buscarlos.

Los nombres de los ejemplos son sintéticos.
