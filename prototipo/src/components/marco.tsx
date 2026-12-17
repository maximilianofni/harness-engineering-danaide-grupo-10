import type { ReactNode } from "react";
import { AlertTriangle, BarChart3, CheckCircle2, LifeBuoy, LogOut, PlusCircle, Ticket, Timer, Users } from "lucide-react";

import { Button } from "./ui/button";
import { Badge } from "./ui/badge";
import { cn } from "../lib/utils";
import { ETIQUETA_ROL, type Rol } from "../lib/datos";
import { useMesa } from "../lib/mesa";
import { Enlace } from "../lib/rutas";
import { BotonTema } from "./tema";

interface ItemMenu {
  a: string;
  texto: string;
  icono: typeof Ticket;
  roles: Rol[];
}

// El menú muestra solo lo que el rol puede usar (MDA-4b y MDA-7).
const MENU: ItemMenu[] = [
  { a: "/tickets", texto: "Tickets", icono: Ticket, roles: ["soporte", "operaciones"] },
  { a: "/tickets/nuevo", texto: "Nuevo ticket", icono: PlusCircle, roles: ["soporte", "operaciones"] },
  { a: "/reportes", texto: "Reportes", icono: BarChart3, roles: ["operaciones"] },
  { a: "/plazos", texto: "Plazos de SLA", icono: Timer, roles: ["soporte", "operaciones"] },
  { a: "/usuarios", texto: "Usuarios", icono: Users, roles: ["operaciones"] },
];

function activo(ruta: string, a: string): boolean {
  if (a === "/tickets") return ruta === "/tickets" || (ruta.startsWith("/tickets/") && ruta !== "/tickets/nuevo");
  return ruta === a;
}

export function Marco({ ruta, children }: { ruta: string; children: ReactNode }) {
  const { sesion, cerrarSesion, aviso } = useMesa();
  if (!sesion) return null;
  const items = MENU.filter((item) => item.roles.includes(sesion.rol));

  return (
    <div className="min-h-screen md:grid md:grid-cols-[240px_1fr]">
      {/* Menú lateral en escritorio; barra superior con desplazamiento en pantallas chicas. */}
      <aside className="sticky top-0 z-30 border-b bg-background md:h-screen md:border-b-0 md:border-r">
        <div className="flex h-14 items-center gap-2 px-4 md:h-16 md:px-5">
          <div className="flex size-8 items-center justify-center rounded-lg bg-primary text-primary-foreground">
            <LifeBuoy className="size-4" aria-hidden />
          </div>
          <div className="leading-tight">
            <p className="text-sm font-semibold">Mesa de Ayuda</p>
            <p className="text-xs text-muted-foreground">Soporte interno</p>
          </div>
        </div>
        <nav aria-label="Principal" className="flex gap-1 overflow-x-auto px-3 pb-2 md:flex-col md:px-3 md:pb-0">
          {items.map(({ a, texto, icono: Icono }) => (
            <Enlace
              key={a}
              a={a}
              aria-current={activo(ruta, a) ? "page" : undefined}
              className={cn(
                "flex shrink-0 items-center gap-2 rounded-md px-3 py-2 text-sm font-medium text-muted-foreground transition-colors hover:bg-accent hover:text-foreground",
                activo(ruta, a) && "bg-accent text-foreground",
              )}
            >
              <Icono className="size-4" aria-hidden />
              {texto}
            </Enlace>
          ))}
        </nav>
      </aside>

      <div className="flex min-w-0 flex-col">
        <header className="flex h-14 items-center justify-end gap-3 border-b bg-background px-4 md:h-16 md:px-8">
          <BotonTema />
          <div className="text-right leading-tight">
            <p className="text-sm font-medium">{sesion.nombre}</p>
            <p className="text-xs text-muted-foreground">@{sesion.usuario}</p>
          </div>
          <Badge variant="secondary">{ETIQUETA_ROL[sesion.rol]}</Badge>
          <Button variant="ghost" size="sm" onClick={cerrarSesion} aria-label="Cerrar sesión">
            <LogOut />
            <span className="hidden sm:inline">Salir</span>
          </Button>
        </header>
        <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-6 md:px-8 md:py-8">{children}</main>
      </div>

      {aviso && (
        <div
          role="status"
          className="fixed bottom-4 right-4 z-50 flex max-w-sm items-center gap-2 rounded-lg border bg-background px-4 py-3 text-sm shadow-lg animate-in fade-in-0 slide-in-from-bottom-2"
        >
          {aviso.tono === "alerta" ? (
            <AlertTriangle className="size-4 shrink-0 text-red-600 dark:text-red-400" aria-hidden />
          ) : (
            <CheckCircle2 className="size-4 shrink-0 text-emerald-600 dark:text-emerald-400" aria-hidden />
          )}
          {aviso.mensaje}
        </div>
      )}
    </div>
  );
}

export function Encabezado({ titulo, descripcion, acciones }: { titulo: string; descripcion?: string; acciones?: ReactNode }) {
  return (
    <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">{titulo}</h1>
        {descripcion && <p className="mt-1 text-sm text-muted-foreground">{descripcion}</p>}
      </div>
      {acciones && <div className="flex gap-2">{acciones}</div>}
    </div>
  );
}
