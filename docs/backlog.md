# Backlog — Mesa de Ayuda

Decisiones ya tomadas:
- Hay cuatro prioridades: baja, media, alta y crítica.
- Un ticket se asigna a un nombre o email libre; no hay usuarios ni login.
- Para cerrar un ticket hace falta al menos una respuesta.
- Escalar un ticket no reinicia los plazos de SLA, que siempre se cuentan desde la creación.
- La categoría es texto libre por ahora. Si más adelante se pasa a una lista cerrada, habrá que definirla.

| Fase | Historia | Depende de | Por qué en este orden |
|---|---|---|---|
| 1 | MDA-1 Crear y consultar | — | Base de todo; incluye el esqueleto del proyecto. |
| 2 | MDA-2 Asignar y responder | 1 | La primera respuesta es la que mide el SLA de primera respuesta. |
| 3 | MDA-5 Escalar de nivel | 1 | Es independiente del SLA y MDA-6 lo reutiliza. |
| 4 | MDA-3 Cerrar | 1, 2 | Completa la máquina de estados y deja el dato que mide el SLA de resolución. |
| 5 | MDA-4 SLA por prioridad | 2, 4 | Necesita la hora de primera respuesta y la de cierre. |
| 6 | MDA-6 SLA vencido | 3, 5 | Junta la detección de vencimientos con el escalamiento. |
| 7 | MDA-7 Reportes | 3, 5, 6 | Usa los niveles y el cumplimiento, calculados a partir de los eventos. |

## Fase 1 — MDA-1 Crear y consultar tickets
- **Objetivo:** registrar tickets de soporte y consultarlos.
- **Alcance:** esqueleto del proyecto (Docker Compose, FastAPI, PostgreSQL, Alembic, pytest); crear un ticket con cliente, categoría, prioridad (baja/media/alta/crítica) y descripción; consultar uno; listarlos con filtros por estado, prioridad y nivel; evento "creado" y consulta del historial de eventos; chequeo de salud del servicio.
- **Fuera de alcance:** asignar, responder, escalar, cerrar y SLA.
- **Resultado esperado:** con `docker compose up` se pueden crear y consultar tickets en una base persistente.
- **Criterios de aceptación:**
  1. `POST /tickets` con datos válidos responde 201 con el ticket en estado `open` y nivel 1.
  2. Si falta un campo o la prioridad no es válida, responde 422 con un mensaje en español.
  3. `GET /tickets/{id}` devuelve el ticket, o 404 si no existe; `GET /tickets` filtra por estado, prioridad y nivel.
  4. Al crear un ticket se registra un evento `created` con la hora UTC.

## Fase 2 — MDA-2 Asignar y responder tickets
- **Objetivo:** que un agente tome un ticket y le conteste al cliente.
- **Alcance:** asignar o reasignar a un nombre o email libre; agregar respuestas; guardar la hora de la primera respuesta; eventos de asignación y de respuesta.
- **Fuera de alcance:** usuarios, login y notificaciones.
- **Resultado esperado:** cada ticket muestra a quién está asignado, sus respuestas y cuándo fue la primera.
- **Criterios de aceptación:**
  1. `POST /tickets/{id}/assign` guarda el responsable, pasa el ticket a `in_progress` y registra un evento.
  2. `POST /tickets/{id}/responses` agrega una respuesta; la primera fija `first_response_at` y las siguientes no lo cambian.
  3. Asignar o responder un ticket cerrado responde 409 (esto se valida cuando exista el cierre, en la fase 4).

## Fase 3 — MDA-5 Escalar de nivel
- **Objetivo:** pasar a un nivel superior de soporte los tickets que el nivel actual no resuelve.
- **Alcance:** escalado manual de 1 a 2 y de 2 a 3, con un motivo obligatorio y un evento con el nivel anterior y el nuevo.
- **Fuera de alcance:** escalado automático (fase 6) y bajar de nivel.
- **Resultado esperado:** el nivel del ticket refleja quién lo atiende, y queda el historial de cada escalamiento.
- **Criterios de aceptación:**
  1. `POST /tickets/{id}/escalate` con un motivo sube un nivel y registra un evento.
  2. Escalar un ticket que ya está en nivel 3 responde 409 y no cambia nada.
  3. Escalar no modifica los plazos de SLA.

## Fase 4 — MDA-3 Cerrar tickets
- **Objetivo:** dar por resuelto un ticket.
- **Alcance:** cerrarlo con una nota de resolución; guardar `closed_at`; `closed` es un estado terminal.
- **Fuera de alcance:** reabrir tickets.
- **Resultado esperado:** el ciclo de vida queda completo y no se pueden modificar los tickets cerrados.
- **Criterios de aceptación:**
  1. `POST /tickets/{id}/close` sobre un ticket con al menos una respuesta lo pasa a `closed` y registra un evento.
  2. Cerrar un ticket sin respuestas responde 409.
  3. Cualquier acción sobre un ticket cerrado (asignar, responder, escalar, cerrar) responde 409.

## Fase 5 — MDA-4 SLA por prioridad
- **Objetivo:** que cada ticket tenga plazos de primera respuesta y de resolución según su prioridad.
- **Alcance:** plazos por prioridad configurados por entorno (principio 9); cálculo de los vencimientos al crear el ticket; indicador de cumplimiento de cada SLA.
- **Fuera de alcance:** horario laboral y feriados (los plazos corren en horas corridas), y acciones ante un vencimiento.
- **Resultado esperado:** cada ticket muestra sus dos vencimientos y si se cumplieron.
- **Criterios de aceptación:**
  1. Al crear un ticket se calculan `first_response_due_at` y `resolution_due_at` según su prioridad.
  2. Con el reloj inyectado: una respuesta anterior al vencimiento marca la primera respuesta como cumplida, y una posterior la marca como incumplida. Con el cierre pasa lo mismo para la resolución.
  3. Cambiar los plazos en el entorno no modifica los tickets que ya existen.

## Fase 6 — MDA-6 SLA vencido: marcar y escalar
- **Objetivo:** detectar los SLA vencidos y actuar sin intervención manual.
- **Alcance:** una función de dominio que busca tickets abiertos con algún SLA vencido, los marca y los escala un nivel. La ejecuta una tarea periódica dentro del servicio, y también se puede disparar con un endpoint interno.
- **Fuera de alcance:** notificaciones (email, Slack, etc.).
- **Resultado esperado:** ningún ticket abierto con un SLA vencido queda sin marcar.
- **Criterios de aceptación:**
  1. Un ticket con un SLA vencido queda marcado (`sla_breached`) y sube un nivel, con un evento cuyo motivo es "SLA vencido".
  2. El proceso es idempotente: correrlo dos veces no escala dos veces por el mismo vencimiento.
  3. Si el ticket ya está en nivel 3, solo se marca.
  4. Los tickets cerrados se ignoran.

## Fase 7 — MDA-7 Reportes para operaciones
- **Objetivo:** que operaciones vea cómo viene el trabajo.
- **Alcance:** cantidad de tickets abiertos por nivel; porcentaje de cumplimiento de SLA (de primera respuesta y de resolución) por prioridad en un rango de fechas.
- **Fuera de alcance:** dashboards, exportación y gráficos.
- **Resultado esperado:** dos endpoints de solo lectura con números que coinciden con los datos.
- **Criterios de aceptación:**
  1. `GET /reports/open-by-level` devuelve la cantidad de tickets abiertos en los niveles 1, 2 y 3.
  2. `GET /reports/sla-compliance?from=&to=` devuelve el cumplimiento por prioridad y por tipo de SLA.
  3. Con datos de prueba conocidos, los reportes devuelven exactamente los valores esperados.

## Preguntas abiertas
- Plazos de SLA de cada prioridad; los tiene que confirmar Martín antes de la fase 5. Hasta entonces se usan como valores por defecto: crítica 1 h / 4 h, alta 4 h / 24 h, media 8 h / 48 h y baja 24 h / 72 h.
