import { AlertTriangle, CheckCircle2, Circle, Layers } from "lucide-react";

import { Badge } from "./ui/badge";
import { cn } from "../lib/utils";
import { ETIQUETA_PRIORIDAD, type Prioridad } from "../lib/datos";

// Colores por prioridad: rojo, naranja, ámbar y gris. Siempre con texto, nunca solo color.
const COLOR_PRIORIDAD: Record<Prioridad, string> = {
  critica: "border-red-200 dark:border-red-900 bg-red-50 dark:bg-red-950/40 text-red-700 dark:text-red-300",
  alta: "border-orange-200 dark:border-orange-900 bg-orange-50 dark:bg-orange-950/40 text-orange-700 dark:text-orange-300",
  media: "border-amber-200 dark:border-amber-900 bg-amber-50 dark:bg-amber-950/40 text-amber-800 dark:text-amber-300",
  baja: "border-zinc-200 dark:border-zinc-700 bg-zinc-50 dark:bg-zinc-800/60 text-zinc-700 dark:text-zinc-300",
};

const PUNTO_PRIORIDAD: Record<Prioridad, string> = {
  critica: "bg-red-500",
  alta: "bg-orange-500",
  media: "bg-amber-500",
  baja: "bg-zinc-400",
};

export function InsigniaPrioridad({ prioridad, className }: { prioridad: Prioridad; className?: string }) {
  return (
    <Badge variant="outline" className={cn(COLOR_PRIORIDAD[prioridad], className)}>
      <span className={cn("size-1.5 rounded-full", PUNTO_PRIORIDAD[prioridad])} aria-hidden />
      {ETIQUETA_PRIORIDAD[prioridad]}
    </Badge>
  );
}

export function InsigniaEstado({ estado }: { estado: "abierto" | "cerrado" }) {
  return estado === "abierto" ? (
    <Badge variant="outline" className="border-sky-200 dark:border-sky-900 bg-sky-50 dark:bg-sky-950/40 text-sky-700 dark:text-sky-300">
      <Circle aria-hidden />
      Abierto
    </Badge>
  ) : (
    <Badge variant="outline" className="border-emerald-200 dark:border-emerald-900 bg-emerald-50 dark:bg-emerald-950/40 text-emerald-700 dark:text-emerald-300">
      <CheckCircle2 aria-hidden />
      Cerrado
    </Badge>
  );
}

export function InsigniaNivel({ nivel }: { nivel: number }) {
  return (
    <Badge variant="outline" className={cn(nivel > 1 && "border-violet-200 dark:border-violet-900 bg-violet-50 dark:bg-violet-950/40 text-violet-700 dark:text-violet-300")}>
      <Layers aria-hidden />
      Nivel {nivel}
    </Badge>
  );
}

export function InsigniaVencido() {
  return (
    <Badge variant="destructive">
      <AlertTriangle aria-hidden />
      SLA vencido
    </Badge>
  );
}
