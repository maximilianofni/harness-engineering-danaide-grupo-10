# Constitución — Mesa de Ayuda

1. **Stack mínimo:** Python 3.12 + FastAPI + PostgreSQL + pytest, todo levantado con `docker compose up`; no se agrega una dependencia sin justificarla en el plan de la fase.
2. **Spec antes que código:** todo cambio nace de una spec en `specs/` ligada a una historia (MDA-n); si el código y la spec no coinciden, se corrige alguno de los dos en el mismo cambio.
3. **Lógica separada de la interfaz:** las reglas de negocio (estados, SLA, escalamiento) viven en `app/domain/` y no importan FastAPI ni SQL; los routers solo validan, delegan y responden.
4. **Tests obligatorios:** cada criterio de aceptación tiene al menos un test de pytest, y `docker compose run --rm api pytest` debe pasar antes de cerrar una fase; el reloj se inyecta para probar los SLA sin esperar.
5. **Persistencia:** PostgreSQL es la única fuente de verdad; el esquema cambia solo mediante migraciones versionadas de Alembic y todas las fechas se guardan en UTC (`timestamptz`).
6. **Idioma:** el código y los identificadores van en inglés; los mensajes de la API, los errores y la documentación van en español.
7. **Estados explícitos:** el ciclo de vida del ticket es una máquina de estados con transiciones definidas en un solo lugar; una transición inválida responde 409 y nunca se aplica a medias.
8. **Auditoría:** cada cambio de un ticket (asignación, respuesta, escalamiento, cierre, vencimiento de SLA) queda como evento inmutable con quién, cuándo y el valor anterior y el nuevo de cada campo que cambió; los reportes se calculan a partir de esos eventos.
9. **Configuración fuera del código:** los plazos de SLA y los secretos se leen del entorno o de la base de datos; en el repo solo hay un `.env.example`, nunca credenciales.
10. **Entregables en verde:** cada entregable deja `main` funcionando con `docker compose up` y con todos los tests en verde.
