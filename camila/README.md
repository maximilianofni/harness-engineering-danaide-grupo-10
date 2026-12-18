# Carpeta de Cami

Trabajo de Cami (UX) en la rama `cami-ux-prueba-curso`. Son propuestas para revisar con el grupo: nada de esto cambia los archivos del grupo (`specs/`, `constitution.md`, el código).

**Presentación de mi propuesta, con todo junto y el prototipo:** [presentacion/](presentacion/) · [verla online](https://claude.ai/artifact/FhGr6Mqwiz7yZGV5jFYRY7)

La carpeta tiene tres partes:

- **[historias/](historias/)**: una carpeta por historia del backlog, con su spec y sus notas de UX/UI.
- **[clases/](clases/)**: una carpeta por clase, con lo que pedía la tarea y lo que hice.
- **[proyecto/](proyecto/)**: propuestas que valen para todo el proyecto (constitución y backlog).

## Historias

| Historia | Qué propongo | Archivos |
|---|---|---|
| MDA-1 Crear y consultar tickets | Título, cliente, categoría, prioridad y descripción obligatorios; listado del más reciente al más antiguo, con filtros y buscador; los tickets sobreviven a un reinicio. 12 criterios | [spec](historias/mda-1-crear-consultar/spec.md) · [simulación](historias/mda-1-crear-consultar/simulacion.html) ([online](https://claude.ai/artifact/VGMnVHnCk2cXWu1Jfyu52n)) |
| MDA-2 Asignar y responder | El admin asigna los tickets que llegan; soporte reasigna solo los suyos; responde la persona asignada; estados abierto → asignado → respondido → finalizado. 12 criterios | [spec](historias/mda-2-asignar-responder/spec.md) · [ux-ui](historias/mda-2-asignar-responder/ux-ui.md) · [simulación](historias/mda-2-asignar-responder/simulacion.html) ([online](https://claude.ai/artifact/P3F1iVRdML7Z2NYkr8EGKB)) |
| MDA-3 Cerrar tickets | Finaliza la persona asignada o el admin, con una resolución para el cliente. El admin puede reabrir. 11 criterios | [spec](historias/mda-3-cerrar/spec.md) · [ux-ui](historias/mda-3-cerrar/ux-ui.md) |
| MDA-4 SLA por prioridad | Plazos de primera respuesta y de resolución por prioridad, por configuración. Desde el 2026-12-18 cuentan en horario hábil (MDA-10). 11 criterios | [spec](historias/mda-4-sla/spec.md) · [ux-ui](historias/mda-4-sla/ux-ui.md) |
| MDA-5 Escalar de nivel | Cada persona de soporte tiene un nivel. Escala la persona asignada o el admin; el admin baja; alguien del nivel nuevo toma el ticket. 12 criterios | [spec](historias/mda-5-escalar/spec.md) · [ux-ui](historias/mda-5-escalar/ux-ui.md) |
| MDA-6 SLA vencido | Marca el ticket y avisa al admin. No escala solo: lo decide una persona. 11 criterios | [spec](historias/mda-6-sla-vencido/spec.md) · [ux-ui](historias/mda-6-sla-vencido/ux-ui.md) |
| MDA-7 Reportes | Abiertos por nivel y cumplimiento de SLA, para el rol nuevo operaciones. 10 criterios | [spec](historias/mda-7-reportes/spec.md) · [ux-ui](historias/mda-7-reportes/ux-ui.md) |
| MDA-8 Línea de tiempo y notas (nueva) | Notas internas del equipo y tiempo por etapa del ticket. 11 criterios | [spec](historias/mda-8-linea-de-tiempo/spec.md) · [ux-ui](historias/mda-8-linea-de-tiempo/ux-ui.md) |
| MDA-9 Esperando al cliente (nueva) | Pausa el plazo de resolución mientras se espera al cliente, con motivo y un máximo de 3 días hábiles. 12 criterios | [spec](historias/mda-9-espera-cliente/spec.md) · [ux-ui](historias/mda-9-espera-cliente/ux-ui.md) |
| MDA-10 Horario hábil (nueva) | Los plazos cuentan de lunes a viernes de 9 a 18; urgente con guardia, a confirmar con Martín. 8 criterios | [spec](historias/mda-10-horario-habil/spec.md) · [ux-ui](historias/mda-10-horario-habil/ux-ui.md) |

## Clases

| Clase | Tarea | Qué hice | Carpeta |
|---|---|---|---|
| 1 | Actividad 1 · Afinar el spec de MDA-1 | Cerré las preguntas abiertas del spec de MDA-1 y reescribí sus 12 criterios | [clase-01](clases/clase-01/) |
| 2 | Tarea 2 · Replanning y próximo spec | Replanning después de MDA-1, borrador de MDA-2 y propuestas de constitución y backlog | [clase-02](clases/clase-02/) |
| 3 | Laboratorio · Harness de equipo | AGENTS.md con su poda, dos skills adaptadas al grupo y un ensayo de cerrar-fase sobre MDA-1 | [clase-03](clases/clase-03/) |
| 4 | Laboratorio · Gates, hook propio y checklist de harness seguro | Revisé el PR de gates del grupo (verde, sin merge), corrí la eval del kit sobre mis 10 specs (100/100), completé el checklist y dejé el plan de dos hooks para aprobar | [clase-04](clases/clase-04/) |
| 5 | Paso 1 · Replanning del backlog para llegar a MDA-6 (prueba) | Propuesta fase por fase, sin editar el backlog: MDA-1 no se tacha (sin merge), se difieren MDA-2, 3 y 7, y propongo MDA-11 para conservar tickets entre reinicios | [clase-05](clases/clase-05/) |

## Proyecto

| Archivo | Qué es |
|---|---|
| [constitucion-propuesta.md](proyecto/constitucion-propuesta.md) | Constitución del grupo con mis cambios: roles (admin, soporte con nivel, operaciones), mail, estados del ticket |
| [backlog-propuesta.md](proyecto/backlog-propuesta.md) | Backlog con una casilla por fase, dos historias nuevas (usuarios y roles; avisos por mail) y links a los borradores |
| [diseno/](proyecto/diseno/) | Revisión de UX de todo el recorrido, UI con Material 3 y [prototipo navegable](https://claude.ai/artifact/87XnG3GeuURVaa4SNonnAU) |
