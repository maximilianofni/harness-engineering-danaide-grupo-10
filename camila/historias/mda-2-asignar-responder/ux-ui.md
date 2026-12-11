# MDA-2 desde UX y UI

Notas de Cami sobre cómo se usa y cómo se ve asignar y responder. El spec describe la API; estas notas describen la experiencia que esa API tiene que hacer posible. Lo que cambie el comportamiento vuelve al [spec](spec.md) como pregunta, no se decide acá.

## Para quién y para qué

| Persona | Qué necesita hacer | Qué le duele hoy |
|---|---|---|
| Admin | Mantener la lista de personas de soporte y asignar los tickets que llegan | No sabe quién está libre ni quién tiene qué |
| Soporte que pasa un ticket suyo | Pasarle un ticket que tiene asignado a la persona correcta | No sabe quién está libre ni quién tiene qué |
| Persona asignada | Ver sus tickets y contarle al cliente cómo avanza | No tiene una "bandeja" propia; el listado es de todos |
| Operaciones (Sofía) | Ver quién tiene cada ticket y si ya se respondió | El ticket no tiene estado ni historial |

## El modelo mental: una bandeja con estados

El equipo piensa el ticket como algo que "pasa de mano en mano" y "avanza": abierto → asignado → respondido → finalizado. La interfaz tiene que mostrar ese avance a simple vista.

- **Estado como chip con texto, color e ícono.** El color solo no alcanza (WCAG 1.4.1, uso del color). Ejemplo: "● Abierto", "◐ Asignado", "✓ Respondido".
- **Nada se esconde.** Todas las personas ven todos los tickets, con su estado y su persona asignada. Un ticket resuelto se ve como "Finalizado" (MDA-3).
- **Vista "Mis tickets".** Con login, el sistema sabe quién es "yo". Una vista filtrada por la persona que entró le da foco a soporte sin esconderle información a operaciones. Para eso, el listado necesita filtrar por estado y por persona asignada (hoy el spec de MDA-1 no lo tiene: pregunta para el equipo).
- **Contadores por estado** arriba del listado ("12 abiertos · 5 asignados · 3 respondidos"), así se ve dónde se acumula el trabajo.

## Flujos

### Asignar

1. Solo el admin ve el botón "Asignar", desde la fila del ticket o desde su detalle. Soporte ve en su lugar "Lo asigna el admin".
2. Un select con buscador con las personas de soporte que cargó el admin (hay que escribir para filtrar si la lista crece).
3. Al confirmar: el chip pasa a "Asignado", aparece el nombre y una línea nueva en el historial. Un mensaje que lea el lector de pantalla (aria-live) confirma: "Asignado a Ana Pérez".

### Reasignar

- Mismo control, con el texto "Reasignar" y la persona actual visible.
- Si el ticket ya tiene respuestas, avisar antes: "Este ticket ya fue respondido por Ana Pérez. Si lo reasignás a Bruno Díaz, vuelve a Asignado hasta que él responda".
- El historial lo cuenta en lenguaje natural: "11/12 10:42 · Ana Pérez → Bruno Díaz".

### Responder

- La respuesta es para el cliente: cuenta cómo avanza el ticket y qué se hizo. El cuadro se llama "Respuesta al cliente" y tiene un texto de ayuda: "Contale al cliente qué hiciste y cómo sigue".
- El cuadro de respuesta va al pie del detalle, debajo de las respuestas anteriores (como un hilo).
- **Si quien mira no es la persona asignada**, el cuadro no se esconde: se muestra deshabilitado con el motivo. "Solo Ana Pérez puede responder este ticket." Solo el admin ve además el atajo "Reasignar", porque soporte no puede reasignar tickets ajenos. Esconder el control confunde; explicarlo enseña la regla.
- Si el ticket no está asignado: el admin ve "Para responder, primero asigná el ticket" con el botón de asignar; soporte ve "Responde la persona asignada al ticket", sin botón, porque no asigna.
- El botón "Enviar respuesta" se activa recién cuando hay texto. Si el texto son solo espacios, el mensaje es: "Escribí una respuesta antes de enviar".

## Textos sugeridos (microcopy)

| Situación | Texto |
|---|---|
| Persona fuera de la lista (R5) | "Esa persona no es de soporte. Elegí una de la lista." |
| Responde quien no está asignado (R9) | "Solo {persona asignada} puede responder este ticket." |
| Respuesta vacía (R10) | "Escribí una respuesta antes de enviar." |
| Ticket inexistente (R12) | "No encontramos el ticket {id}. Puede que el id esté mal escrito." |
| Bandeja vacía | "No tenés tickets asignados. Los nuevos te los asigna un admin." |

## Qué mejorar respecto de MDA-1 (UI)

1. **Filtros que faltan:** por estado y por persona asignada. Son los primeros que va a pedir soporte cuando exista MDA-2.
2. **Detalle del ticket:** hoy solo hay listado y obtener por id. MDA-2 necesita una vista de detalle con datos, estado, historial y respuestas.
3. **Prioridad y estado juntos y consistentes:** la prioridad ya usa colores; el estado tiene que usar otra forma (chip con ícono) para que no se confundan.
4. **Orden del listado:** "más reciente primero" sirve para encontrar, pero para trabajar conviene ordenar por prioridad y antigüedad. Es una decisión de producto para MDA-4 (SLA).

## Accesibilidad mínima

- Botones y controles de al menos 44 px y con foco visible.
- Todo se puede hacer con teclado: asignar, reasignar, responder.
- Los cambios de estado se anuncian con aria-live.
- Contraste AA en chips y textos chicos.

## Riesgos de experiencia

- **"Solo la persona asignada responde" puede frenar la atención** si esa persona no está (vacaciones, fin de turno). La salida es reasignar rápido, por eso reasignar tiene que estar a un clic desde el cuadro de respuesta.
- **Todo depende de Usuarios y roles.** Sin login, la interfaz no sabe quién es "yo": la vista "Mis tickets" y la regla de quién responde necesitan esa historia antes.
- **Sin aviso, la persona no se entera.** Hasta que exista Avisos por mail, quien recibe un ticket tiene que entrar a "Mis tickets" para verlo. Un contador de tickets nuevos ayuda.
- **Dos personas asignando a la vez.** Si alguien asignó el ticket mientras otra persona miraba la pantalla, mostrar "Este ticket se acaba de asignar a Bruno Díaz" en lugar de pisarlo en silencio.

## Métricas para saber si funciona

- Tiempo desde que se crea un ticket hasta que se asigna.
- Tiempo hasta la primera respuesta (ya queda guardado por R8; lo usa MDA-4).
- Cantidad de reasignaciones por ticket: muchas indican que se asigna mal la primera vez.

Los nombres de personas de los ejemplos son sintéticos.
