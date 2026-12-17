# Prototipo navegable: Mesa de Ayuda

Prototipo de pantallas para revisar el flujo con el equipo. Usa **datos de ejemplo**:
no se conecta a la API y los cambios se pierden al recargar la página.

## Cómo entrar

| Usuario  | Rol         | Contraseña        |
|----------|-------------|-------------------|
| `sofia`  | Operaciones | `contrasena-demo` |
| `martin` | Soporte     | `contrasena-demo` |

La pantalla de inicio también tiene botones de acceso rápido.

## Qué se puede recorrer

- **Tickets**: los vencidos sin respuesta aparecen primero; hay pestañas, búsqueda y filtro por prioridad.
- **Nuevo ticket**: muestra el plazo de cada prioridad.
- **Detalle**: asignar responsable, responder y editar la respuesta, cambiar la prioridad, escalar o bajar de nivel, cerrar con motivo, y ver el historial.
- **Plazos de SLA**: soporte solo puede verlos; operaciones puede editarlos.
- **Usuarios** (solo operaciones): crear y desactivar usuarios.
- **Reportes** (solo operaciones): resumen, cumplimiento del SLA, motivos de cierre, escalamientos y carga por responsable, filtrados por período.

**Modo claro y oscuro:** el botón con el sol o la luna, arriba a la derecha (también en el inicio
de sesión), cambia el modo. La primera vez se usa el del sistema y después se recuerda la elección.

El reloj del prototipo arranca el 17/12/2026 a las 14:00 UTC. Cada 30 segundos se revisan
los tickets vencidos y se escalan una vez, como hace la API (MDA-6).

## Estilo

La paleta, la tipografía y los bordes salen del tema **"Discord"** de tweakcn
(https://tweakcn.com/themes/cmnuxxdex000304jp6puf82w1). Tomamos de esa referencia los gestos de la interfaz
(menú por categorías, panel de usuario abajo, avatares, contadores rojos, campos rellenos) y un tono cercano.
No usamos su nombre ni su logo. Un cambio sobre el tema: el gris de los textos secundarios en modo claro
se oscureció un poco para llegar al contraste mínimo de accesibilidad.

## Técnica

Vite + React + TypeScript + Tailwind, con componentes al estilo [shadcn/ui](https://ui.shadcn.com/).

```bash
npm install
npm run dev
```

La carpeta `.figma/make` tiene los scripts que usa Figma Make para levantarlo y publicarlo.
