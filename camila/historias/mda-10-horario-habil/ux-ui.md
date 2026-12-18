# MDA-10 desde UX y UI

Notas de Cami sobre cómo se ven los plazos en horario hábil. El [spec](spec.md) describe el comportamiento; estas notas, la experiencia.

## El problema que resuelve

Con tiempo corrido, un ticket de prioridad baja creado el viernes a la noche vence el sábado, cuando nadie trabaja. El plazo deja de ser creíble y el equipo empieza a ignorar los vencimientos.

## Cómo se muestra el tiempo

- **Siempre con día y hora reales:** "Vence lun 11:00". Nadie tiene que hacer la cuenta del horario hábil.
- **El tiempo restante cuenta solo horas hábiles:** "Vence en 2 h hábiles". En el detalle, una línea aclara: "Cuenta de lunes a viernes de 9 a 18".
- **Fuera de horario**, en lugar del tiempo restante: **"⏸ Reloj detenido hasta lun 9:00"**, sin color. Así nadie se asusta un sábado.
- **Urgente con guardia (si se confirma):** el plazo dice "corre las 24 h", para que se entienda por qué un urgente avanza de noche.

## Qué cambia en otras pantallas

- **Reportes:** una nota debajo del cumplimiento: "Los plazos se miden en horario hábil".
- **Nuevo ticket:** al elegir la prioridad se muestra el plazo en horas hábiles ("Alta · 1ª respuesta en 4 h hábiles").

## Riesgos de experiencia

- **Confundir horas hábiles con horas reales.** Por eso el vencimiento siempre se muestra como fecha y hora reales.
- **Un urgente a la noche sin guardia** espera hasta el día siguiente. Si eso no es aceptable para el negocio, la respuesta es la guardia (R5), y lo decide Martín.
