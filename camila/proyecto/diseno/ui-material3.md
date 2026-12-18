# UI con Material 3

Propuesta de Cami. Explica qué componentes y qué estilos de Material 3 usa la Mesa de Ayuda, y por qué. La referencia es el [Material 3 Design Kit de la comunidad de Figma](https://www.figma.com/design/cgKEaKXWycG2K2IVLhtAAU/Material-3-Design-Kit--Community-?node-id=11-1833); las razones de UX están en la [revisión de UX](revision-ux.md). El [prototipo](prototipo.html) aplica todo esto.

## Estructura de pantalla

Se usa el **layout canónico "list-detail"** de Material 3: la lista de tickets a la izquierda y el detalle a la derecha. Por qué: la tarea de soporte es recorrer una cola y atender un ticket tras otro, y con este layout se pasa de uno al siguiente sin volver atrás.

| Ancho de ventana (clases de Material 3) | Navegación | Contenido |
|---|---|---|
| Expandida, más de 840 dp (escritorio, uso principal de soporte) | **Navigation rail** a la izquierda, con el botón flotante "Nuevo ticket" arriba | Lista (400 dp) y detalle lado a lado |
| Mediana, de 600 a 840 dp | Navigation rail | Lista y detalle lado a lado, más angostos |
| Compacta, menos de 600 dp (celular) | **Navigation bar** abajo | La lista ocupa la pantalla. Al tocar un ticket, el detalle la reemplaza y tiene flecha para volver. El botón flotante queda abajo a la derecha. |

En el prototipo, el corte a la vista compacta está en 760 px, para que la lista y el detalle no queden demasiado apretados.

## Componentes por pantalla

| Lugar | Componente de Material 3 | Por qué este y no otro |
|---|---|---|
| Destinos (Sin asignar, Mis tickets…) | Navigation rail / navigation bar, con **indicador activo** y **badge** | Entre 2 y 4 destinos por rol: es el rango que Material 3 recomienda para la navegación principal |
| Crear ticket | **FAB** en el rail | Es la acción que inicia el trabajo: Material 3 ubica la acción principal de la pantalla en el FAB |
| Formulario de ticket nuevo | **Side sheet** en pantallas anchas, a pantalla completa en celular | Se completa sin perder de vista la lista |
| Buscar | **Search bar** | Un solo campo para título o id (MDA-1 R5 y R9) |
| Filtros | **Filter chips** con menú desplegable; "Vencidos" es un chip de encendido y apagado | Los chips de filtro muestran el filtro activo con un tilde y se combinan (MDA-1 R8). Si no entran en una línea, pasan a la siguiente: un filtro que no se ve no se usa. |
| Orden | Filter chip con menú: "Vence antes" o "Más reciente" | Hace visible el orden actual |
| Filas de ticket | **List item** de tres líneas | Tres niveles de información (ver la revisión de UX, sección 4) |
| Asignar en la fila, Tomar | **Filled tonal button** | Es una acción importante pero no la principal de la pantalla: Material 3 usa tonal para eso |
| Enviar respuesta, botón del próximo paso | **Filled button** | La acción principal del momento: uno solo por zona |
| Reasignar, Finalizar, Escalar | **Outlined button** | Acciones secundarias con la misma jerarquía entre sí |
| Bajar de nivel | **Icon button** (⋮) con **menú** | Es una corrección poco frecuente, así que va escondida (nota de MDA-5) |
| Elegir persona | **Menu** con una persona por fila y su carga | Más rápido que un diálogo: 1 clic para abrir y 1 para elegir |
| Motivo, resolución | **Basic dialog** con **text field** delineado | Para lo que pide confirmar y escribir algo antes de un cambio importante |
| Respuesta al cliente | **Outlined text field** de varias líneas, fijo al pie | Siempre a mano. Se llama igual que en la nota de MDA-2. |
| Estado, prioridad, nivel, cliente | **Assist chips** sin acción, con ícono y texto | Material 3 no tiene un componente de "etiqueta"; esta es la forma más cercana del kit |
| Plazos de SLA | **Linear progress indicator** | Muestra cuánto del plazo se usó, además del texto |
| Confirmaciones ("Asignado a Ana Pérez") | **Snackbar** | Material 3 lo usa para confirmar una acción sin interrumpir. Se anuncia con aria-live. |
| Período del reporte | **Segmented button** | Tres opciones excluyentes: 7 días, este mes o personalizado |
| Números del reporte | **Outlined cards** | Se pueden tocar: llevan a la lista filtrada |

## Color

Se usa el **esquema base del kit**: color semilla `#6750A4`, claro y oscuro. No se inventa una paleta nueva, así la propuesta queda alineada con el kit y cualquier persona del equipo puede seguirla en Figma.

| Rol de color de Material 3 | Para qué se usa |
|---|---|
| `primary` | Acción principal (Enviar, botón del próximo paso) y barras de progreso |
| `secondary-container` | Destino activo, fila seleccionada, chips activos, botones tonales |
| `tertiary-container` | **Por vencer**: menos del 25 % del plazo |
| `error-container` / `error` | **Vencido** o **incumplido** |
| `surface-container-*` | Fondos de paneles, búsqueda, menús y diálogos, según su altura |
| `inverse-surface` | Snackbar |

**La regla principal es que el color se usa solo para el tiempo.**
- La prioridad no lleva color: se distingue por ícono y texto (urgente ⏫, alta ↑, media =, baja ↓).
- El estado del ticket tampoco: también usa ícono y texto.
- Por qué: si la prioridad urgente y el vencido fueran rojos los dos, rojo dejaría de querer decir "ya es tarde". Además, la prioridad ya pesa en el tiempo, porque define el plazo (MDA-4 R1).

Material 3 no tiene un rol de color "éxito" (verde). No se agrega: "cumplido" se muestra con un ícono de tilde y texto, sin color, porque no pide ninguna acción.

## Tipografía

Se usa Roboto, con la escala tipográfica de Material 3:

| Estilo | Uso |
|---|---|
| Headline small (24) | Título del ticket en el detalle |
| Title large (22) | Título de cada pantalla |
| Title medium (16, medium) | Título del ticket en la fila |
| Body large (16) | Próximo paso, resolución, campos de texto |
| Body medium (14) | Datos de la fila, descripción, actividad |
| Label medium (13, medium) | Etiquetas de la navegación y de los campos |
| Display small (36) | Números grandes de los reportes |

Label medium mide 12 en Material 3; acá se sube a 13 para que se lea mejor. La única excepción es el número de los badges, que queda en 11, como en el kit.

## Íconos

Material Symbols Outlined, con relleno en el destino activo (como indica Material 3). Los íconos del sistema son estos:

| Significado | Ícono |
|---|---|
| Abierto · Asignado · Respondido · Finalizado | `radio_button_unchecked` · `person` · `mark_chat_read` · `check_circle` |
| Urgente · Alta · Media · Baja | `keyboard_double_arrow_up` · `keyboard_arrow_up` · `drag_handle` · `keyboard_arrow_down` |
| En plazo · Vencido · Cumplido | `schedule` · `error` · `check` |
| Escalar · Bajar · Reasignar | `arrow_upward` · `arrow_downward` · `swap_horiz` |

## Forma y espaciado

- **Formas de Material 3:**
  - chips: 8 dp;
  - tarjetas y filas: 12 dp;
  - paneles y botón flotante: 16 dp;
  - diálogos: 28 dp;
  - botones: forma de píldora.
- **Grilla:** de 4 dp, con márgenes de 16 a 24 dp.
- **Tamaño mínimo para tocar:** 40 dp para los botones de Material 3; filas y elementos de menú de 48 dp.

## Accesibilidad

- **Contraste AA:** los colores del esquema base de Material 3 lo cumplen en sus pares de color (`on-*`).
- **Teclado:**
  - todo se puede hacer con teclado;
  - los menús se recorren con las flechas y Escape cierra menús, diálogos y la hoja lateral;
  - el foco vuelve al botón que abrió cada uno.
- **Lector de pantalla:**
  - los badges de la navegación se leen como "Mis tickets, 2 pendientes";
  - las confirmaciones se anuncian una sola vez (aria-live polite);
  - las barras del SLA dicen qué porcentaje del plazo se usó.
- **El reloj no se anuncia cada minuto:** solo cambia el texto (nota de MDA-4).
- **Modo oscuro:** sigue el sistema operativo y usa el esquema oscuro del kit.

## Qué falta para pasarlo a Figma

El prototipo está en HTML. Para armarlo en Figma con el kit:
1. Duplicar el kit en el Figma del grupo.
2. Armar tres pantallas de 1440 × 900, una por rol: admin en "Sin asignar", soporte en "Mis tickets" y operaciones en "Reportes".
3. Usar las instancias del kit de la tabla de componentes, sin desvincularlas.

Puedo hacerlo si el grupo tiene un archivo de Figma donde trabajar.
