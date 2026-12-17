import { AlertTriangle, CheckCircle2, Circle, Layers } from "lucide-react";

import { Badge } from "./ui/badge";
import { cn } from "../lib/utils";
import { ETIQUETA_PRIORIDAD, type Prioridad } from "../lib/datos";

// Colores por prioridad: rojo, naranja, ámbar y gris. Siempre con texto, nunca solo color.
const COLOR_PRIORIDAD: Record<Prioridad, string> = {
  critica: "border-red-200 bg-red-50 text-red-700",
  alta: "border-orange-200 bg-orange-50 text-orange-700",
  media: "border-amber-200 bg-amber-50 text-amber-800",
  baja: "border-zinc-200 bg-zinc-50 text-zinc-700",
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
    <Badge variant="outline" className="border-sky-200 bg-sky-50 text-sky-700">
      <Circle aria-hidden />
      Abierto
    </Badge>
  ) : (
    <Badge variant="outline" className="border-emerald-200 bg-emerald-50 text-emerald-700">
      <CheckCircle2 aria-hidden />
      Cerrado
    </Badge>
  );
}

export function InsigniaNivel({ nivel }: { nivel: number }) {
  return (
    <Badge variant="outline" className={cn(nivel > 1 && "border-violet-200 bg-violet-50 text-violet-700")}>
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
