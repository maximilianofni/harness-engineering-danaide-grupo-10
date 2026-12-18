# Estilo del prototipo v2

El prototipo v2 combina la **estructura** de Material 3 con la **estética** de la pantalla de referencia que eligió Cami: un panel de ventas con paneles blancos redondeados, píldoras y lila. El v1 ([prototipo.html](prototipo.html)) no se borra: queda como la versión Material 3 clásica.

## Qué se mantiene de Material 3

| Qué | Por qué |
|---|---|
| Diseño lista-detalle | Es el patrón canónico de Material 3 para bandejas: se elige a la izquierda y se trabaja a la derecha, sin cambiar de pantalla |
| Filter chips, segmented buttons, menús, diálogos, hoja lateral, snackbar, badges | Son componentes que la gente ya conoce; cambia la piel, no el comportamiento |
| Navigation bar abajo en el celular | En pantallas angostas el pulgar llega abajo, no a las pestañas de arriba |
| Roles de color y modo oscuro | Se siguen calculando con `light-dark()`; cada color tiene su par oscuro |
| Íconos Material Symbols y textos con estado | El estado nunca depende solo del color |

## Qué se toma de la pantalla de referencia

| Qué | Dónde | Por qué |
|---|---|---|
| Fondo gris claro y paneles blancos con bordes de 24 px | Toda la app | Separa la lista del detalle sin líneas; se lee como dos "hojas" |
| Pestañas en forma de píldora arriba, la activa en lila | Navegación en computadora | Con 2 a 4 destinos por rol entran arriba y dejan todo el ancho al trabajo |
| Píldora negra para lo importante y gris para lo secundario | Prioridad y estado (negra), id (gris), nivel y cliente (contorno) | Jerarquía en tres niveles sin usar color: el color queda solo para el tiempo |
| Números grandes y finos | Tiempo que queda en el detalle, cifras de reportes | Lo primero que hay que leer de un ticket es cuánto tiempo queda |
| Botones de contorno en píldora con ícono | Barra de acciones del ticket | Las acciones secundarias se ven juntas y no compiten con el próximo paso |
| Tarjeta lila destacada | Próximo paso | Es la única tarjeta "de acción"; el resto es información |
| Barras apiladas, con rayado para lo que todavía no terminó | Reportes y línea de tiempo | El rayado distingue "en curso" de "a tiempo" sin un color más |
| Campos en píldora gris | Buscador | Se reconoce como campo sin bordes duros |
| Tipografía geométrica (Outfit) | Toda la app | Es la familia de la referencia; tiene números claros para tiempos |

## La regla de color no cambia

El color sigue reservado al **tiempo**:

- rosa: por vencer (queda menos del 25 % del plazo);
- rojo: vencido o tarde;
- verde menta: cumplido a tiempo (es nuevo en v2: en la referencia el verde es "bien", y acá solo aparece cuando el plazo se cumplió);
- lila: selección y próximo paso, nunca un estado del ticket.

La prioridad urgente es una píldora negra con ícono, no roja: si urgente y vencido fueran rojos, el rojo dejaría de avisar.

## Lo nuevo que se ve en v2

- **Responder al cliente | Nota interna**: botón segmentado arriba del cuadro de texto. La nota se ve con borde punteado, candado y el texto "Solo lo ve el equipo". Quien no es la persona asignada solo puede dejar notas. Operaciones no ve el cuadro.
- **Línea de tiempo de atención**: barra con el tiempo de cada etapa (sin asignar, cada persona, esperando al cliente) y filtros Todo, Al cliente, Notas y Eventos.
- **Esperando al cliente**: botón "Esperar al cliente" con motivo; el plazo de resolución se detiene; "El cliente respondió" lo reanuda con un clic; a los 3 días hábiles se reanuda solo.
- **Horario hábil**: de lunes a viernes de 9 a 18. Fuera de horario se ve "Reloj detenido hasta lun 09:00". Arriba hay un interruptor para probar los urgentes con guardia (24 h) o en horario hábil, porque eso lo tiene que confirmar Martín.
- **"+1 día"** además de "+1 hora": los datos empiezan un viernes a las 10, así que con un clic se ve el fin de semana.
