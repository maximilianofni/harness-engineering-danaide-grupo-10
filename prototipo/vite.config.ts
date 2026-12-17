import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// En Figma Make el prototipo se sirve desde FIGMA_PUBLIC_URL. Localmente, rutas relativas.
// La navegación usa el hash de la URL (#/tickets), así que no depende de la ruta base.
const enFigma = Boolean(process.env.FIGMA);

export default defineConfig({
  plugins: [react()],
  base: process.env.FIGMA_PUBLIC_URL || "./",
  server: enFigma ? { allowedHosts: true } : {},
});
