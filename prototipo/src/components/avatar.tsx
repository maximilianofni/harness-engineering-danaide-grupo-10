import { cn } from "../lib/utils";

// Colores de avatar por defecto: violeta, verde, amarillo, rojo, rosa y gris.
const COLORES = ["bg-indigo-500", "bg-emerald-600", "bg-amber-500", "bg-rose-500", "bg-pink-500", "bg-slate-500"];

function colorPara(clave: string): string {
  let suma = 0;
  for (const letra of clave) suma = (suma * 31 + letra.charCodeAt(0)) >>> 0;
  return COLORES[suma % COLORES.length];
}

function iniciales(nombre: string): string {
  const partes = nombre.trim().split(/\s+/).filter(Boolean);
  const letras = partes.length > 1 ? partes[0][0] + partes[1][0] : (partes[0] ?? "?").slice(0, 1);
  return letras.toUpperCase();
}

const TAMANOS = { xs: "size-5 text-[10px]", sm: "size-7 text-xs", md: "size-9 text-sm" };

// Avatar redondo con iniciales; el color sale siempre igual para la misma persona.
export function Avatar({
  nombre,
  clave = nombre,
  tamano = "sm",
  enLinea = false,
  className,
}: {
  nombre: string;
  clave?: string;
  tamano?: keyof typeof TAMANOS;
  enLinea?: boolean;
  className?: string;
}) {
  return (
    <span className={cn("relative inline-flex shrink-0", className)}>
      <span
        className={cn(
          "inline-flex items-center justify-center rounded-full font-semibold text-white",
          TAMANOS[tamano],
          colorPara(clave),
        )}
        aria-hidden
      >
        {iniciales(nombre)}
      </span>
      {enLinea && (
        <span
          className="absolute -bottom-0.5 -right-0.5 size-3 rounded-full border-2 border-sidebar bg-emerald-500"
          title="En línea"
        />
      )}
    </span>
  );
}
