# Plan de implementación — MDA-1 Crear y consultar tickets

Estado: propuesta revisable. Sigue [spec.md](spec.md), [constitution.md](../../constitution.md) y el backlog en [backlog.md](../backlog.md).

## A. Enfoque

MDA-1 se implementa como una API FastAPI sobre Python 3.12, con módulos separados por responsabilidad: rutas HTTP, schemas de validación (Pydantic), servicio de tickets con las reglas de negocio y un repositorio en memoria detrás de una interfaz. La configuración entra por variables de entorno, sin valores de secretos en el repositorio. Las pruebas son con pytest y el cliente de prueba de FastAPI, llamando a la API desde afuera. Las rutas propuestas son `POST /tickets` (R1), `GET /tickets/{id}` (R2) y `GET /tickets` (R3). R5 se cumple con dos endpoints distintos, cada uno con sus propios tests. La persistencia es en memoria durante la ejecución del proceso. PostgreSQL queda para una fase posterior, y ese desvío de la constitución queda registrado en la decisión D1. **Actualización (T9, 2026-12-15):** la persistencia pasó a base de datos, PostgreSQL en ejecución y SQLite en tests. Ver D1 y D10.

## B. Decisiones por defecto

Son propuestas revisables, no decisiones definitivas.

| ID | Decisión | Justificación | Alternativa descartada | Criterios cubiertos |
|---|---|---|---|---|
| D1 (cambiada en T9, el 2026-12-15) | Repositorio en base de datos con SQLAlchemy: PostgreSQL (psycopg) en ejecución y SQLite en tests. La URL entra por `DATABASE_URL`; sin ella, SQLite local. | Lo decidió el responsable el 2026-12-11 (antes era en memoria, un desvío de la constitución). Los tickets sobreviven a un reinicio. SQLAlchemy permite la misma lógica en PostgreSQL y en SQLite. | Mantener el repositorio en memoria. | R4 |
| D2 | IDs UUID generados por el servidor. | Un identificador no secuencial no revela cuántos tickets existen. Es un valor técnico que no depende del negocio. | Entero incremental. | R1, R2 |
| D3 | `POST /tickets` devuelve 201 con el ticket creado en el cuerpo. | Permite al cliente conocer el ID sin una segunda consulta. Confirmar con Martín, porque la pregunta abierta del spec sigue sin respuesta. | Devolver solo un acuse sin el ticket. | R1 |
| D4 | Consultar un ticket inexistente devuelve 404. | Es el código HTTP estándar para un recurso que no existe. | Devolver 200 con cuerpo vacío. | R2 |
| D5 | Listar sin tickets devuelve 200 con una lista vacía. | Una lista vacía es un resultado válido, no un error. | Devolver 404. | R3 |
| D6 | Datos inválidos al crear devuelven 422 y no persisten nada. | FastAPI y Pydantic validan la entrada antes de llegar al servicio. La constitución exige validar entradas. | Aceptar la entrada y limpiar después. | R1 |
| D7 | Sin filtros, orden configurable ni paginación en MDA-1. El orden es por fecha de creación ascendente, con desempate por ID. | Es el mínimo que hace determinístico el listado. Los filtros no están en el spec. | Orden por última modificación. | R3 |
| D8 (confirmada el 2026-12-11) | Contrato mínimo del ticket. Al crear, `titulo` (texto no vacío) es obligatorio y `descripcion` (texto) es opcional. La respuesta incluye `id` (UUID), `titulo` y `descripcion`. Confirmada el 2026-12-11. No se escribe en el spec. | Ningún campo está definido en el spec, así que es una decisión técnica provisoria y no un requisito. | Esperar la respuesta de Martín antes de escribir T2. | R1, R2, R3 |
| D9 (propuesta, a revisar por el grupo) | Un título de solo espacios cuenta como vacío y se rechaza con 422, sin persistir. El título válido se guarda tal como llega, sin recortar espacios. | Un ticket sin texto en el título no identifica el pedido. Es la misma regla que el título vacío de D8. No recortar evita cambiar datos que el usuario mandó. | Aceptarlo (comportamiento anterior) o recortar los espacios al guardar. | R1 |
| D10 (propuesta, a revisar por el grupo) | Las tablas se crean al arrancar la app si no existen. Sin migraciones por ahora. | Alcanza mientras ninguna historia cambie una tabla existente. | Sumar una herramienta de migraciones desde MDA-1. | R4 |

## C. Lo que el spec no contempla

Cada punto indica si requiere consulta humana o si puede resolverse como decisión técnica por defecto.

1. **Campos del ticket y obligatoriedad.** El spec no nombra ningún campo. Si faltan datos al crear, la respuesta es 422 (D6). Qué campos son obligatorios es una decisión de producto de Martín. **Requiere consulta humana.** Test propuesto: `test_r1_rechaza_creacion_sin_campos_obligatorios`.
2. **Campos devueltos por R2 y R3.** No están definidos. **Requiere consulta humana.** Mientras tanto, la respuesta incluye los campos de creación más el ID.
3. **Uso del listado por operaciones.** Sofía debe confirmar si la primera vista de operaciones es el listado de MDA-1 o los reportes de MDA-7. **Requiere consulta humana.** No bloquea la implementación.
4. **Orden ante creaciones simultáneas.** Dos tickets creados en el mismo instante no tienen un orden definido. **Puede resolverse como decisión técnica por defecto** (D7). Test propuesto: `test_r3_lista_tickets_en_orden_de_creacion`.
5. **Retención tras reinicio.** El spec no lo define. Por D1, los tickets se pierden al reiniciar el proceso. **Requiere consulta humana** antes de la fase de persistencia.
6. **Identificador inexistente en formato inválido.** Un ID que no es UUID, por ejemplo `abc`. **Puede resolverse como decisión técnica por defecto:** 404, igual que un ID inexistente. Test propuesto: `test_r2_id_con_formato_invalido_devuelve_404`.

## D. Validación

- **Cobertura de criterios.** Cada `R1` a `R5` tiene al menos un test con nombre `test_rN_...`. Los criterios con varias condiciones se verifican por separado. Por ejemplo, R1 comprueba que la creación válida devuelve 201 y que la inválida devuelve 422 sin persistir.
- **Correspondencia criterio-test.** La tabla de trazabilidad del PR (T7) enlaza cada criterio con sus tests y su implementación.
- **Suite completa.** Se ejecuta pytest completo después de cada tarea, y debe quedar en verde.
- **Cobertura de código.** La constitución no fija un porcentaje mínimo. Se reporta con pytest-cov. El umbral de 80% es una propuesta que requiere confirmación.
- **Calidad y seguridad.** La constitución no define linter ni chequeo de tipos. Se propone ruff y mypy como decisión a confirmar. No hay secretos en el repositorio, `.env` no se versiona y solo se usan datos sintéticos.
- **Ausencia de regresiones.** Cada tarea se valida con la suite completa antes de marcarse como completada.
