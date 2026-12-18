# Revisión de UX: recorrido y usabilidad de la Mesa de Ayuda

Propuesta de Cami. Revisa las notas de UX de MDA-1 a MDA-7 como un solo producto y ordena la información para que el recorrido se entienda y se haga con pocos clics. Cada decisión dice **por qué** se tomó y de dónde sale: un criterio del spec, una nota de UX o una guía de Material 3. La interfaz está en el [prototipo](prototipo.html) y los componentes en [ui-material3.md](ui-material3.md).

## Conclusión

Por separado, las notas de cada historia funcionan. Juntas, proponen **siete lugares distintos** para mirar tickets: listado, "Mis tickets", "Para tomar", filtro de vencidos, avisos en la barra superior, contadores por estado y reportes. Además, cada ticket muestra **siete señales a la vez**: prioridad, estado, nivel, dos SLA, marca de vencido y persona asignada.

La propuesta ordena eso en tres reglas:

1. **Cada rol entra directo a su trabajo.** Ve entre 2 y 4 destinos, y el primero es su tarea principal.
2. **Cada ticket muestra una sola señal de tiempo y un solo "próximo paso".** Lo demás está en el detalle.
3. **El color se usa solo para el riesgo de tiempo.** Así, lo que está en rojo es lo único urgente.

Con esto, las tareas frecuentes se hacen en 1 o 2 clics (ver la tabla de recorridos).

## 1. Lo que encontré en las propuestas actuales

| # | Problema | Dónde | Qué hice |
|---|---|---|---|
| 1 | Cada historia agrega su propia bandeja, sin un mapa común. Quien usa el sistema no sabe dónde buscar. | Notas de MDA-2, 4, 5, 6 y 7 | Un mapa de navegación por rol (sección 3) |
| 2 | Siete señales por ticket en la fila del listado: se leen todas igual y no se ve qué es urgente | Notas de MDA-1, 2, 4, 5 y 6 | Jerarquía: tres líneas por fila, una sola señal de tiempo (sección 4) |
| 3 | El color se usa para la prioridad (simulación de MDA-1), para el SLA y para el vencido. Rojo puede querer decir "urgente" o "vencido". | Simulación de MDA-1 y nota de MDA-4 | El color queda solo para el tiempo. La prioridad va con ícono y texto. |
| 4 | Ocultar o deshabilitar: MDA-2 muestra deshabilitado, MDA-7 oculta y MDA-3 explica con texto. No hay una regla. | Notas de MDA-2, 3 y 7 | Una regla única (sección 5) |
| 5 | La nota de MDA-2 le ofrecía "¿Reasignarlo?" a cualquiera que no fuera la persona asignada, pero soporte solo reasigna sus tickets. Contradecía el spec (MDA-2 R3 y R5). | Nota de MDA-2 | Corregida: el atajo lo ve solo el admin |
| 6 | La nota de MDA-2 le mostraba a soporte "Asigná el ticket" con un botón, pero soporte no asigna (MDA-2 R2) | Nota de MDA-2 | Corregida: soporte ve "Responde la persona asignada" |
| 7 | "Pedí ayuda para escalarlo", pero la persona asignada puede escalar sola (MDA-5 R2) | Nota de MDA-6 | Corregida: "escalalo si no lo podés resolver" |
| 8 | Avisos como ícono en la barra superior, pero son una cola de trabajo con acciones (reasignar, escalar) | Nota de MDA-6 | Pasan a ser un destino de la navegación (sección 3) |
| 9 | El orden "más reciente primero" (MDA-1 R7) sirve para buscar, no para trabajar. La nota de MDA-4 lo señalaba, pero ningún spec permite ordenar por vencimiento. | Spec de MDA-1 y nota de MDA-4 | Dos órdenes según la vista. Pregunta para el spec (sección 7). |
| 10 | Respuestas e historial se mostraban por separado. Quien toma un ticket escalado tiene que reconstruir la historia (riesgo "perder el hilo" de MDA-5). | Notas de MDA-2 y 5 | Una sola línea de tiempo, "Actividad" |

Las correcciones 5, 6, 7 y 8 ya están hechas en las notas de [MDA-2](../../historias/mda-2-asignar-responder/ux-ui.md) y [MDA-6](../../historias/mda-6-sla-vencido/ux-ui.md).

## 2. Principios

Son los criterios con los que se tomaron todas las decisiones. Cuando dos se contradicen, gana el de más arriba.

1. **Lo urgente primero.** El sistema existe para cumplir plazos (MDA-4 y MDA-6). Lo que vence antes se ve antes.
2. **Una pantalla, una tarea.** Cada rol tiene un destino principal que responde "¿qué tengo que hacer ahora?".
3. **El sistema dice el próximo paso.** Cada ticket abre con una frase que dice qué hacer y quién lo hace, en lugar de dejar que la persona lo deduzca de los estados.
4. **Prevenir el error antes que explicarlo** (heurística de Nielsen 5). Por ejemplo, al asignar solo se ofrecen personas del nivel del ticket, así el rechazo de MDA-5 R10 no puede pasar desde la pantalla.
5. **Reconocer antes que recordar** (heurística 6). Los botones dicen el resultado: "Escalar a nivel 2", no "Escalar".
6. **El color no es la única señal** (WCAG 1.4.1). Todo estado tiene texto e ícono.

## 3. Mapa de navegación por rol

Material 3 recomienda entre 3 y 7 destinos en la barra de navegación. Acá cada rol ve entre 2 y 4, y el primero es su pantalla de inicio.

| Rol | Destinos, en orden | Pantalla de inicio | Por qué |
|---|---|---|---|
| Admin | **Sin asignar** · Avisos · Todos · Reportes | Sin asignar | Su tarea diaria es repartir lo que entra (MDA-2 R2). Los avisos son lo segundo: piden decidir (MDA-6 R7). |
| Soporte nivel 1 | **Mis tickets** · Todos | Mis tickets | Solo trabaja lo que le asignan. Nunca toma tickets (MDA-5 R9). |
| Soporte nivel 2 y 3 | **Mis tickets** · Para tomar · Todos | Mis tickets | Primero termina lo suyo. "Para tomar" muestra un contador para que lo pendiente no se pierda (MDA-5 R8). |
| Operaciones | **Reportes** · Todos | Reportes | Su pregunta es "¿se cumple lo prometido?" (MDA-7). No modifica tickets (MDA-7 R10). |

- **"Todos" es para buscar, no para trabajar.** Tiene todos los filtros y el buscador, y ordena por "Más reciente" (MDA-1 R7).
- **Las vistas de trabajo** (Sin asignar, Mis tickets y Para tomar) ordenan por **"Vence antes"**.
- **El contador de cada destino es un badge de Material 3**, y cuenta solo lo que pide una acción: en "Mis tickets", los que todavía no respondiste; en "Avisos", los que no viste. No reemplaza a los "contadores por estado" que proponía la nota de MDA-2: esos van a los reportes, donde se analizan.

## 4. Qué se ve de cada ticket

### En la fila del listado (tres líneas, de lo más importante a lo menos)

1. **Título.** Es lo que se reconoce.
2. **Id · cliente · prioridad · nivel.** El nivel aparece solo en "Sin asignar" y "Todos", donde se mezclan niveles. En "Mis tickets" todos son de tu nivel, así que sobra.
3. **Estado · persona asignada · una señal de tiempo.** La señal es el SLA que está corriendo: primero el de 1ª respuesta y, cuando se respondió, el de resolución. Si venció, dice "Venció 1ª respuesta hace 2 h". Así la marca de vencido de MDA-6 y el SLA de MDA-4 se leen en un solo lugar.

La señal de tiempo es la única con color, y tiene tres niveles:

| Situación | Cómo se ve | Por qué |
|---|---|---|
| En plazo | Ícono de reloj y texto, sin color | No compite con lo urgente |
| Por vencer: queda menos del 25 % del plazo (propuesta de la nota de MDA-4) | Fondo `tertiary-container` | Avisa antes de que sea tarde |
| Vencido | Fondo `error-container` e ícono de error | Lo único en rojo es lo que ya pasó |

### En el detalle (de arriba hacia abajo)

1. **Título y etiquetas**: estado con la persona, prioridad, nivel, cliente y categoría.
2. **Próximo paso**: una frase y, cuando corresponde, el botón principal. Por ejemplo: "Te toca responder. Venció 1ª respuesta hace 2 h." o "Sin asignar. Asignalo a alguien de nivel 1." [Asignar]
3. **Otras acciones**, como botones delineados: Reasignar, Finalizar, Escalar a nivel N. "Bajar de nivel" va en el menú de más acciones (⋮), porque es una corrección que solo hace el admin (nota de MDA-5).
4. **Resolución**, si el ticket está finalizado, destacada (nota de MDA-3).
5. **Los dos SLA**, cada uno con estado, vencimiento y una barra del plazo usado (MDA-4 R10).
6. **Descripción.**
7. **Actividad**: respuestas al cliente (como mensajes) y eventos (asignó, escaló, venció) en una sola línea de tiempo.
8. **Respuesta al cliente**, fija al pie, para que esté siempre a mano sin hacer scroll.

## 5. Regla única: ocultar, deshabilitar o explicar

| Caso | Qué se hace | Ejemplo |
|---|---|---|
| Tu rol **nunca** puede hacerlo | Se oculta | Operaciones no ve ningún botón (MDA-7 R10). Soporte no ve "Reabrir" (MDA-3 R9). |
| Tu rol puede, pero **no en este ticket o no ahora** | Se deshabilita y se dice por qué | "Solo Ana Pérez puede responder este ticket." |
| Lo hace **otra persona** | Una frase dice quién | "Sin asignar. Lo asigna un admin." "Para reabrirlo, pedíselo a un admin." |

Por qué: ocultar lo que nunca vas a usar reduce el ruido. Ocultar lo que sí podés hacer en otro momento confunde ("¿dónde estaba el botón?"). Explicarlo enseña la regla.

## 6. Recorridos y cantidad de clics

Se cuentan los clics desde la pantalla de inicio del rol. Escribir no cuenta.

| Tarea | Rol | Recorrido | Clics | Cómo se logró |
|---|---|---|---|---|
| Asignar un ticket nuevo | Admin | **Asignar** en la fila → elegir persona | **2** | El botón está en la fila: no hace falta abrir el ticket. El menú solo ofrece personas del nivel del ticket, con su carga ("3 activos"). |
| Responder lo más urgente | Soporte | Escribir → **Enviar** | **1** | En pantallas anchas, "Mis tickets" abre solo el ticket que vence antes |
| Responder otro ticket | Soporte | Abrir el ticket → escribir → **Enviar** | **2** | Respuesta fija al pie del detalle |
| Reasignar un ticket propio | Soporte | **Reasignar** → elegir persona | **2** | Si ya estaba respondido, el menú avisa que vuelve a Asignado: un aviso en el mismo menú, sin otro diálogo |
| Finalizar | Soporte o admin | **Finalizar** → escribir resolución → **Finalizar** | **2** | El diálogo pide la resolución y evita cerrar por error (nota de MDA-3) |
| Escalar | Soporte o admin | **Escalar a nivel N** → escribir motivo → **Escalar** | **2** | El botón dice a qué nivel va |
| Tomar un ticket escalado | Soporte N2 y N3 | Para tomar → **Tomar** | **2** | Sin diálogo de confirmación: es poco riesgoso, y si otra persona lo tomó antes, el sistema avisa |
| Atender un aviso de vencido | Admin | Avisos → **Reasignar** en el aviso → elegir persona (o **Escalar** → motivo → **Escalar**) | **3** | El aviso trae ticket, SLA, nivel y persona: se decide sin abrir el ticket (nota de MDA-6) |
| Ver el cumplimiento de SLA | Operaciones | Ninguno | **0** | Reportes es su pantalla de inicio |
| Pasar de un número a los tickets | Operaciones o admin | Tarjeta "Nivel 1" | **1** | Abre "Todos" filtrado por nivel y sin finalizar (nota de MDA-7) |
| Ir a un ticket por id | Todos | Escribir el id → Enter | **0** | El buscador acepta título o id. Con un id exacto abre el ticket directo (MDA-1 R5). |
| Crear un ticket | Admin o soporte | **Nuevo ticket** → completar → **Crear** | **2** | Botón flotante siempre visible. La prioridad se elige de una lista que muestra el plazo de cada una. |

## 7. Lo que la interfaz necesita y los specs todavía no tienen

Son preguntas para el grupo, no decisiones tomadas. El prototipo ya las muestra para que se puedan evaluar.

1. **Ordenar por vencimiento.** MDA-1 R7 ordena del más reciente al más antiguo y no hay otra opción. Las vistas de trabajo necesitan "vence antes". ¿Se suma a MDA-4?
2. **Filtros por estado, nivel y persona asignada.** MDA-1 R8 solo filtra por prioridad, cliente y categoría. "Mis tickets", "Para tomar" y "Sin asignar" son, en el fondo, esos filtros. ¿Se suman a MDA-2 y MDA-5?
3. **Quién crea tickets.** Ningún spec lo dice. El prototipo deja crear al admin y a soporte, y no a operaciones (MDA-7 R10).
4. **Avisos vistos.** El contador cuenta los avisos no vistos, pero MDA-6 R8 no guarda si un aviso se vio. ¿Se suma?
5. **Carga por persona.** El menú de asignar muestra cuántos tickets activos tiene cada persona. Es un cálculo sobre el listado, no un dato nuevo, pero conviene confirmarlo.

## 8. Cómo saber si funciona

Para probar con 3 a 5 personas del equipo, con el prototipo:

- **Tareas:** "Asigná el ticket más urgente", "Respondé lo que vence antes", "Escalá un ticket que no podés resolver" y "¿Qué nivel tiene más vencidos?".
- **Medir:** si completa la tarea sin ayuda, cuántos clics hace frente a los de la tabla, y dónde duda.
- **Señales de problema:**
  - abre "Todos" para trabajar, en lugar de su bandeja;
  - busca un botón que estaba oculto por su rol;
  - no distingue "por vencer" de "vencido".

Los nombres de personas y clientes del prototipo son inventados.
