# MDA-7 desde UX y UI

Notas de Cami sobre cómo se ven los reportes. El [spec](spec.md) describe qué números devuelve el sistema; estas notas, cómo se leen.

## Para quién y para qué

| Persona | Qué necesita | Qué le preocupa |
|---|---|---|
| Operaciones | Ver de un vistazo dónde está el problema y explicarlo | Números sin contexto |
| Admin | Decidir cuántas personas poner en cada nivel | Reportes que no llevan a una acción |

## Pantalla de reportes

Una sola pantalla, con dos bloques en este orden: primero lo urgente (ahora), después la tendencia (período).

**1. Abiertos por nivel (ahora)**

- Tres tarjetas, una por nivel: "Nivel 1 · 12 abiertos · 3 vencidos".
- Los vencidos van como número y texto, no solo como color.
- Cada tarjeta lleva a la bandeja filtrada por ese nivel: del número se pasa a la acción.

**2. Cumplimiento de SLA (período)**

- Selector de período con atajos: "Últimos 7 días", "Este mes" y "Personalizado".
- Dos números grandes: "1ª respuesta: 92 % a tiempo" y "Resolución: 85 % a tiempo".
- Debajo, una tabla por prioridad con cantidades, no solo porcentajes: "urgente · 18 de 20 a tiempo".
- Los tickets en curso se aclaran aparte: "Además, 6 tickets todavía están en plazo y no se cuentan".
- Si es un gráfico, que sea de barras horizontales por prioridad, con el valor escrito en cada barra.

## Textos sugeridos

| Situación | Texto |
|---|---|
| Sin datos (R7) | "Todavía no hay tickets con el SLA cerrado en este período." |
| Período al revés (R8) | "La fecha de inicio tiene que ser anterior a la de fin." |
| Operaciones intenta una acción (R10) | No se muestran los botones. Si llega igual: "Tu rol es de consulta: no podés modificar tickets." |

## Accesibilidad

- Cada gráfico tiene su tabla con los mismos datos, accesible para lector de pantalla.
- Los porcentajes llevan la cantidad al lado ("92 %, 46 de 50"): un porcentaje solo puede engañar con pocos tickets.
- El contraste de las barras y las tarjetas cumple AA.

## Riesgos de experiencia

- **Porcentajes con pocos casos.** "100 %" con un solo ticket no dice nada: por eso siempre va la cantidad al lado.
- **Usar el reporte para culpar.** Por eso no hay reportes por persona en esta historia.
- **Reportes que nadie mira.** Que cada número lleve a la bandeja filtrada los vuelve útiles en el día a día.
