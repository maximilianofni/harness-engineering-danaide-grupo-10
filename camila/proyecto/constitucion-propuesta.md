# Constitución — Mesa de Ayuda (propuesta de Cami)

> **Propuesta de Cami (2026-12-11).** Es una copia de [constitution.md](../../constitution.md) del grupo con cambios para revisar. La del grupo no cambia hasta que el equipo los apruebe.
>
> Cambios respecto de la del grupo:
>
> 1. **Sección 1:** suma los roles admin y soporte a la audiencia, y dos objetivos nuevos: usuarios y avisos por mail.
> 2. **Sección 2:** el aviso por mail es la única integración externa, y queda a definir.
> 3. **Sección 4:** define usuarios con login y dos roles (admin y soporte). Antes decía que no había autenticación.
> 4. **Sección 4:** los datos de las personas usuarias también son sintéticos.
> 5. **Sección nueva 6:** el ciclo de vida del ticket, con sus cuatro estados.
> 6. **Sección 5:** una sola casilla por fase en el backlog.
> 7. **Secciones 1 y 6 (agregado al escribir MDA-3 a MDA-7):** el rol operaciones, de solo lectura; el nivel de cada persona de soporte; el nivel del ticket y la marca de vencido.
>
> Lo nuevo o cambiado está marcado con **[Cambio]**.

Gobierno del proyecto. Un spec que contradiga esta constitución se corrige antes de implementar. El comportamiento de cada historia se escribe en su spec, no aquí.

El encargo está en [README.md](../../README.md). El orden de implementación está en mi [propuesta de backlog](backlog-propuesta.md).

## 1. Misión y audiencia

Mesa de Ayuda ofrece una API de tickets de soporte con SLA por prioridad y escalamiento en tres niveles.

El problema que resuelve es el que enuncian los stakeholders: hace falta esa API para crear y operar tickets de soporte, con vencimientos según la prioridad y escalamiento en los niveles 1, 2 y 3.

Audiencia:

- Martín, soporte y producto.
- Sofía, operaciones.
- Lucía, ingeniería y mantenimiento.

**[Cambio]** Personas que usan el sistema, según su rol:

- **admin:** da de alta y mantiene a las personas usuarias. Asigna los tickets que llegan y puede reasignar cualquiera.
- **soporte:** recibe tickets asignados y les responde a los clientes. Puede reasignar solo los tickets que tiene asignados. Cada persona de soporte tiene un nivel, 1, 2 o 3, que le da el admin.
- **operaciones:** consulta tickets y reportes. Es de solo lectura: no crea, asigna, responde, finaliza ni escala.

Objetivos del producto, en el alcance de las historias MDA-1 a MDA-7:

- Crear tickets de soporte y consultarlos.
- Asignar un ticket y responderlo.
- Cerrar un ticket.
- Definir vencimientos según la prioridad.
- Escalar un ticket entre los niveles 1, 2 y 3.
- Marcar un ticket con el SLA vencido y escalarlo.
- Ofrecer reportes para operaciones.

**[Cambio]** Objetivos nuevos, propuestos por Cami:

- Identificar a cada persona usuaria y su rol (historia Usuarios y roles).
- Avisar por mail cuando se asigna un ticket (historia Avisos por mail).

## 2. Stack y arquitectura

Tecnologías confirmadas por el encargo:

- Python 3.12
- FastAPI
- PostgreSQL
- SQLite para tests
- pytest
- Docker Compose

La arquitectura es la de una API. Los módulos separan responsabilidades. El stack vive en esta constitución. Los specs no eligen librerías, persistencia ni códigos propios de un framework.

Principios de diseño justificados por el encargo:

- Modularidad: cada módulo tiene una responsabilidad reconocible.
- Configuración por variables de entorno. Las reglas de negocio no se hardcodean.
- Validación de entradas. Las reglas concretas de cada operación viven en el spec de su historia.
- Cada criterio `R<n>` tiene al menos un test.
- Todo cambio entra por Merge Request con revisión humana.

Esta constitución no incorpora agentes, modelos de lenguaje, memoria de conversación ni human-in-the-loop de un agente. Ninguna historia del encargo los pide.

**[Cambio]** La única integración externa es el envío de mails de la historia Avisos por mail. El servicio de mail lo elige el equipo cuando llegue esa historia. En los tests no se envían mails reales.

## 3. Calidad

Cada historia tiene un spec con estas secciones: contexto, historias de usuario, criterios de aceptación en EARS, fuera de alcance, preguntas abiertas y trazabilidad a Jira.

Los criterios de aceptación se escriben en EARS y llevan id `R1`, `R2`, `R3` y los siguientes que hagan falta. Cada criterio es atómico y verificable.

Cada `R<n>` tiene al menos un test.

Escribir el spec no cierra la fase. La casilla del backlog se marca cuando el comportamiento de la historia y sus tests están hechos y el cambio entra por Merge Request con revisión humana.

Una historia no se marca hecha si falta un requisito de su spec o un test obligatorio.

El encargo no confirma linter, formateador ni chequeo de tipos. Esta constitución no los nombra.

El manejo de errores de negocio no se cataloga aquí. Cada spec lo define cuando el encargo no lo hizo. Un fallo no se documenta como éxito.

## 4. Seguridad y datos

Confirmado por el encargo:

- Solamente datos sintéticos.
- Ningún secreto en el repositorio. `.env` no se versiona.
- La configuración entra por variables de entorno.
- Las entradas se validan. El spec de cada historia fija qué es válido en esa operación.

**[Cambio]** Usuarios y roles:

- Cada persona entra al sistema con su usuario. Sin usuario no se puede operar.
- Hay dos roles: admin y soporte. Qué puede hacer cada rol lo fija el spec de cada historia.
- Solo el admin da de alta, edita y da de baja usuarios.
- Las contraseñas nunca se guardan en texto plano ni se versionan.
- **Los datos de las personas usuarias también son sintéticos:** nombres y mails inventados, en los tests, en los ejemplos y en las demos.

Los stakeholders no definieron auditoría de operaciones ni retención. Esta constitución no inventa ese modelo. El spec de la historia que lo necesite lo pregunta antes de fijarlo.

## 5. Forma de trabajo

1. Leer [README.md](../../README.md), esta constitución y el backlog.
2. Preguntar lo que no esté claro, agrupado por archivo, y esperar la respuesta.
3. Preparar el borrador, presentarlo y escribir los archivos solo después de la aprobación explícita.
4. Trabajar una fase del backlog por vez, en orden, empezando por la primera casilla sin marcar. **[Cambio]** Cada fase tiene una sola casilla en el backlog.
5. Escribir el spec de esa historia y enlazarla. El spec no contiene decisiones de stack.
6. Mantener la trazabilidad historia de Jira, spec, criterios `R<n>` y tests.
7. Con el spec acordado, seguir test, implementación y validación. Escribir el spec no marca la casilla. La casilla se marca cuando el comportamiento y sus tests están hechos.
8. No se abre la fase siguiente con la anterior sin cerrar.
9. El cambio entra por Merge Request con revisión humana. No hay commit, merge ni push sin autorización explícita.

## 6. Ciclo de vida del ticket **[Cambio: sección nueva]**

Todas las historias usan estos estados, con estos nombres:

| Estado | Qué significa | Lo define |
|---|---|---|
| `abierto` | Ticket creado, sin persona asignada | MDA-1 y MDA-2 |
| `asignado` | Tiene una persona de soporte a cargo, que todavía no respondió | MDA-2 |
| `respondido` | La persona asignada ya le respondió al cliente | MDA-2 |
| `finalizado` | El pedido se resolvió | MDA-3 |

Los tickets no se esconden: todas las personas usuarias ven todos los tickets, con su estado y su persona asignada.

Además del estado, cada ticket tiene:

- **Nivel** 1, 2 o 3. Arranca en 1 y cambia al escalar o bajar (MDA-5). Solo se asigna a personas de soporte de su mismo nivel.
- **Marcas de vencido**, una por SLA que venció sin su evento (MDA-6). No son un estado: se conservan aunque después se responda o se finalice.
