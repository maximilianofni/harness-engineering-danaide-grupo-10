# Eval del kit sobre mis specs

La eval de la clase 4 (`evals/eval_spec.py`, en la rama `gates` del grupo) solo mira `specs/*/spec.md`. Mis specs están en `camila/historias/`, así que **el CI no los evalúa**. Los evalué yo con la misma rúbrica.

## Cómo la corrí

- En esta computadora no hay Python, así que pasé la rúbrica tal cual a JavaScript y la corrí en Chrome:
  - las mismas 6 reglas y los mismos pesos;
  - umbral 70 y como mucho 12 criterios;
  - la misma lista de palabras de stack.
- **Control positivo:** el spec del grupo, `specs/001-tickets/spec.md`, saca 100, igual que en el CI del PR #1, donde el check "Eval de los specs" dio verde.
- **Control negativo:** un spec armado con errores a propósito saca 20/100. Detecta los ids salteados, la forma EARS, las secciones que faltan y el stack (PostgreSQL, HTTP).

## Resultado

| Spec | Puntaje | Criterios |
|---|---|---|
| `specs/001-tickets/spec.md` (grupo) | 100 | 5 |
| MDA-1 Crear y consultar | 100 | 12 |
| MDA-2 Asignar y responder | 100 | 12 |
| MDA-3 Cerrar | 100 | 11 |
| MDA-4 SLA por prioridad | 100 | 11 |
| MDA-5 Escalar | 100 | 12 |
| MDA-6 SLA vencido | 100 | 11 |
| MDA-7 Reportes | 100 | 10 |
| MDA-8 Línea de tiempo y notas | 100 | 11 |
| MDA-9 Esperando al cliente | 100 | 12 |
| MDA-10 Horario hábil | 100 | 8 |

## Cómo leerlo

- La eval mide **forma**: ids sin saltos, EARS, tamaño, secciones y que no aparezca el stack. No mide si los criterios dicen algo útil.
- El spec del grupo tiene 5 criterios muy generales ("deberá crear ese ticket") y saca lo mismo que uno con 12 criterios concretos. Por eso la clase insiste en que la eval va junto con la revisión de una persona.
- Cuatro de mis specs están justo en el tope de 12 (MDA-1, MDA-2, MDA-5 y MDA-9). Si crecen, la eval baja 20 puntos y hay que partirlos.

## Confirmación con el script real (2026-12-18)

Con Python instalado, corrí `evals/eval_spec.py` de la rama `gates`, sin cambios, sobre una copia de los specs (el del grupo y mis 10). **Los 11 sacan 100/100**, igual que la versión en JavaScript. También corrí los tests del código del grupo en `main`: **16 pasan**.
