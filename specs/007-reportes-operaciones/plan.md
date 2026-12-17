# Plan de implementación — MDA-7 Reportes para operaciones

Estado: propuesta revisable. Sigue [spec.md](spec.md), [constitution.md](../../constitution.md) y el backlog en [backlog.md](../backlog.md). Parte de lo construido en MDA-1 a MDA-6.

## A. Enfoque

MDA-7 agrega un módulo de reportes de solo lectura. Cada reporte toma los tickets del servicio de tickets, ya completos con su estado, nivel, escalamientos y marca de vencido. Después filtra por período y cuenta. No toca la base directamente, no guarda nada y no hay tablas nuevas.

Rutas, todas solo para operaciones:

| Reporte | Ruta | Criterios |
|---|---|---|
| Resumen | `GET /reportes/resumen` | R6 |
| Cumplimiento del SLA | `GET /reportes/sla` | R7, R8, R9 |
| Motivos de cierre | `GET /reportes/motivos-cierre` | R10 |
| Escalamientos | `GET /reportes/escalamientos` | R11, R12 |
| Carga por responsable | `GET /reportes/carga-por-responsable` | R13 |

Todas aceptan `?desde=2026-12-01&hasta=2026-12-31`, ambas opcionales (R3 a R5).

Formato de las respuestas. Todas repiten el período pedido:

```json
{"periodo": {"desde": "2026-12-01", "hasta": "2026-12-31"},
 "total": 10, "abiertos": 4, "cerrados": 6}
```

```json
{"periodo": {"desde": null, "hasta": null},
 "por_prioridad": {
   "critica": {"a_tiempo": 3, "tarde": 1, "vencidos_sin_respuesta": 1,
               "cumplimiento_porcentaje": 60.0, "promedio_horas_respuesta": 2.5},
   "alta": {"…": "…"}, "media": {"…": "…"}, "baja": {"…": "…"}},
 "total": {"…": "…"}}
```

```json
{"periodo": {"…": "…"}, "motivos": {"resuelto": 5, "duplicado": 1, "fuera de alcance": 0}}
```

```json
{"periodo": {"…": "…"}, "tickets_por_nivel": {"1": 7, "2": 2, "3": 1},
 "escalamientos_manuales": 4, "escalamientos_automaticos": 2}
```

```json
{"periodo": {"…": "…"},
 "responsables": {"ana": {"abiertos": 2, "vencidos": 1}, "bruno": {"abiertos": 0, "vencidos": 0}},
 "sin_responsable": {"abiertos": 1, "vencidos": 0}}
```

## B. Decisiones por defecto

Son propuestas revisables, no decisiones definitivas.

| ID | Decisión | Justificación | Alternativa descartada | Criterios cubiertos |
|---|---|---|---|---|
| D1 | Porcentaje de cumplimiento = a tiempo ÷ (a tiempo + tarde + vencidos sin respuesta) × 100, con un decimal. Un ticket sin respuesta que todavía no venció no cuenta: aún está en plazo. Sin tickets que contar → `null`. | Mide solo lo que ya se sabe si cumplió o no. Un vencido sin respuesta ya incumplió. | Contar solo los respondidos: escondería los vencidos sin respuesta. | R7 |
| D2 | Tiempo promedio de respuesta = promedio de horas entre la creación y la respuesta de los tickets respondidos, con un decimal. Sin respondidos → `null`. | Un ticket sin respuesta todavía no tiene tiempo de respuesta. | Contar hasta ahora los no respondidos. | R8 |
| D3 | Período por día de creación, en UTC, con formato `AAAA-MM-DD`. Las dos fechas son inclusivas: `hasta=2026-12-31` incluye todo el 31. | Es lo que se espera al pedir "diciembre". UTC como el resto del sistema (D3 de MDA-2). | Fecha y hora exactas: más difícil de usar. | R3, R4 |
| D4 | Fecha con otro formato, o `desde` posterior a `hasta` → 422. | Datos inválidos, como en el resto de la API. | Invertirlas en silencio. | R5 |
| D5 | Con un período pedido, los tickets sin fecha de creación (anteriores a MDA-4) quedan afuera. Sin período, cuentan en todos los reportes salvo en el de SLA (R9). | No se sabe si se crearon en el período. | Contarlos siempre. | R3, R9 |
| D6 | El reporte de SLA muestra siempre las cuatro prioridades, con ceros si no hay tickets. | La respuesta tiene siempre la misma forma. | Mostrar solo las que tienen tickets. | R7 |
| D7 | Motivos de cierre: primero todos los motivos de la configuración, en su orden, con 0 si no se usaron. Después, en orden alfabético, los motivos que figuran en tickets cerrados pero ya no están en la configuración. | Un motivo sin usar también es un dato. Un motivo quitado de la lista no hace desaparecer los cierres viejos. | Mostrar solo los usados. | R10 |
| D8 | Tickets por nivel: todos los tickets del período, abiertos y cerrados, según su nivel actual. Siempre muestra los niveles 1, 2 y 3. | Es la foto completa de cuánto se escala. | Solo abiertos. | R11 |
| D9 | Escalamientos manuales y automáticos: cuenta cada cambio de nivel del historial de los tickets del período, subidas y bajadas. Manual = con usuario; automático = sin usuario (D4 de MDA-6). | Reusa la regla de MDA-6. | Contar tickets escalados en lugar de escalamientos. | R12 |
| D10 | Carga por responsable: solo tickets abiertos, según su responsable actual. Muestra a todos los responsables de la configuración, con 0 si no tienen tickets, y además a los que tienen tickets pero ya no están en la lista. Los tickets abiertos sin responsable van aparte, en `sin_responsable`. "Vencidos" usa la marca de MDA-6. | Muestra también a quien está libre y no esconde los tickets sin asignar. | Agregar "sin responsable" como si fuera una persona. | R13 |
| D11 | Rutas bajo `/reportes`, solo para operaciones. Soporte → 403. Sin sesión → 401. | Permisos de MDA-4b (D6 de MDA-4b). | — | R1, R2 |
| D12 | Los reportes se calculan en memoria a partir del listado de tickets. La marca de vencido usa el mismo reloj que el listado (D8 de MDA-6). | Reusa las reglas ya probadas y evita duplicarlas en consultas a la base. | Consultas de agregación en la base: más rápidas con muchos tickets, pero repiten la lógica. | R1 |

## C. Lo que el spec no contempla

Las cinco preguntas abiertas del spec se resuelven así:
1. **Fórmula del porcentaje.** D1.
2. **Tickets sin fecha de creación con un período pedido.** D5.
3. **Motivos y responsables sin tickets.** D7 y D10: aparecen con 0.
4. **Tickets abiertos sin responsable.** D10: van aparte.
5. **Niveles.** D8: todos los tickets del período.

## D. Validación

- **Cobertura de criterios.** Cada `R1` a `R13` tiene al menos un test con nombre `test_rN_...`.
- **Correspondencia criterio-test.** La tabla de trazabilidad del PR (T7) enlaza cada criterio con sus tests y su implementación.
- **Suite completa.** Se ejecuta pytest completo después de cada tarea, incluidos los 239 tests de MDA-1 a MDA-6, y debe quedar en verde. El recorrido de rutas de MDA-4b comprueba que las rutas nuevas piden sesión.
- **Cobertura de código.** Se reporta con pytest-cov.
- **Seguridad.** Sin secretos en el repositorio. Los reportes no exponen contraseñas ni tokens.
- **PostgreSQL real.** Queda pendiente probar con `docker compose up` en una máquina con Docker.
