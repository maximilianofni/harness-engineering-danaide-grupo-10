# MDA-8 desde UX y UI

Notas de Cami sobre cómo se usa y cómo se ve la línea de tiempo y las notas internas. El [spec](spec.md) describe el comportamiento; estas notas, la experiencia.

## Para quién y para qué

| Persona | Qué necesita | Qué le preocupa |
|---|---|---|
| Persona asignada | Anotar lo que prueba mientras resuelve | Que una nota le llegue al cliente por error |
| Quien toma un ticket escalado | Entender todo lo que pasó sin preguntar | Empezar de cero |
| Otra persona del equipo | Sugerir algo sin tener el ticket | Tener que escalarlo para poder opinar |
| Operaciones | Saber dónde se demora la atención | Números que culpan a la última persona |

## El cuadro para escribir: dos modos bien distintos

- Arriba del cuadro, un **segmented button** con dos opciones: **"Responder al cliente"** y **"Nota interna"**.
- **Por qué dos modos tan marcados:** el error más grave es que una nota interna le llegue al cliente. Por eso la diferencia se ve en cuatro lugares a la vez:
  1. el texto del botón ("Enviar al cliente" o "Guardar nota");
  2. el texto de ayuda ("Solo lo ve el equipo");
  3. un ícono de candado;
  4. el fondo del cuadro, con borde punteado.
- **Para quien no tiene el ticket asignado**, el modo "Nota interna" es el único: no puede responderle al cliente (MDA-2 R9), pero sí aportar.
- **No se usa un color de alerta para las notas.** El color sigue reservado para el tiempo (ver la [revisión de UX](../../proyecto/diseno/revision-ux.md)).

## La línea de tiempo

1. **Arriba, el tiempo por etapa**, como una barra dividida en tramos proporcionales: "Sin asignar 2 h · Ana (N1) 3 h · Esperando al cliente 1 día · Bruno (N2) 40 min". Cada tramo tiene texto, no solo color.
2. **Abajo, todo lo que pasó, en orden**:
   - las respuestas al cliente, como mensajes;
   - las notas internas, como mensajes con borde punteado y candado;
   - los eventos (asignó, escaló, venció, se puso en espera), como una línea corta.
3. **Filtros de la línea**: "Todo · Al cliente · Notas · Eventos". Un ticket largo puede tener decenas de entradas.

## Textos sugeridos

| Situación | Texto |
|---|---|
| Ayuda del modo nota | "Solo lo ve el equipo. No le llega al cliente." |
| Nota vacía (R3) | "Escribí la nota antes de guardarla." |
| Nota guardada | "Nota guardada. Solo la ve el equipo." |
| Operaciones (R2) | El cuadro no se muestra: su rol es de consulta. |

## Riesgos de experiencia

- **Mandar al cliente algo interno.** Se mitiga con los cuatro cambios visuales del cuadro y porque el modo elegido se ve en el botón.
- **Línea de tiempo larga.** Se mitiga con el resumen por etapa arriba y los filtros.
- **Usar el tiempo por etapa para culpar.** El resumen describe etapas, no evalúa personas, y los reportes muestran promedios por nivel, no por persona.

Los nombres de los ejemplos son sintéticos.
