import type { ReactNode } from "react";
import { AlertTriangle, BarChart3, CheckCircle2, LifeBuoy, LogOut, PlusCircle, Ticket, Timer, Users } from "lucide-react";

import { Button } from "./ui/button";
import { Avatar } from "./avatar";
import { BotonTema } from "./tema";
import { cn } from "../lib/utils";
import { ETIQUETA_ROL, ahora, estaVencido, type Rol } from "../lib/datos";
import { useMesa } from "../lib/mesa";
import { Enlace } from "../lib/rutas";

interface ItemMenu {
  a: string;
  texto: string;
  icono: typeof Ticket;
  roles: Rol[];
}

// El menú se agrupa por categorías y muestra solo lo que el rol puede usar (MDA-4b y MDA-7).
const CATEGORIAS: { titulo: string; items: ItemMenu[] }[] = [
  {
    titulo: "Atención",
    items: [
      { a: "/tickets", texto: "Tickets", icono: Ticket, roles: ["soporte", "operaciones"] },
      { a: "/tickets/nuevo", texto: "Nuevo ticket", icono: PlusCircle, roles: ["soporte", "operaciones"] },
    ],
  },
  {
    titulo: "Seguimiento",
    items: [{ a: "/reportes", texto: "Reportes", icono: BarChart3, roles: ["operaciones"] }],
  },
  {
    titulo: "Configuración",
    items: [
      { a: "/plazos", texto: "Plazos de SLA", icono: Timer, roles: ["soporte", "operaciones"] },
      { a: "/usuarios", texto: "Usuarios", icono: Users, roles: ["operaciones"] },
    ],
  },
];

function activo(ruta: string, a: string): boolean {
  if (a === "/tickets") return ruta === "/tickets" || (ruta.startsWith("/tickets/") && ruta !== "/tickets/nuevo");
  return ruta === a;
}

// Contador rojo y redondo, como una notificación.
function Contador({ valor, etiqueta }: { valor: number; etiqueta: string }) {
  return (
    <span
      className="ml-auto inline-flex h-4 min-w-4 items-center justify-center rounded-full bg-destructive px-1 text-[10px] font-bold leading-none text-destructive-foreground"
      aria-label={etiqueta}
    >
      {valor}
    </span>
  );
}

export function Marco({ ruta, children }: { ruta: string; children: ReactNode }) {
  const { sesion, cerrarSesion, aviso, tickets } = useMesa();
  if (!sesion) return null;

  const momento = ahora();
  const urgentes = tickets.filter((t) => estaVencido(t, momento) && !t.respuesta).length;
  const categorias = CATEGORIAS.map((c) => ({ ...c, items: c.items.filter((i) => i.roles.includes(sesion.rol)) })).filter(
    (c) => c.items.length > 0,
  );

  const enlace = ({ a, texto, icono: Icono }: ItemMenu) => (
    <Enlace
      key={a}
      a={a}
      aria-current={activo(ruta, a) ? "page" : undefined}
      className={cn(
        "flex shrink-0 items-center gap-2 rounded-md px-2.5 py-1.5 text-sm font-medium text-muted-foreground transition-colors hover:bg-foreground/5 hover:text-foreground",
        activo(ruta, a) && "bg-foreground/10 text-foreground",
      )}
    >
      <Icono className="size-4" aria-hidden />
      {texto}
      {a === "/tickets" && urgentes > 0 && (
        <Contador valor={urgentes} etiqueta={`${urgentes} ${urgentes === 1 ? "vencido" : "vencidos"} sin respuesta`} />
      )}
    </Enlace>
  );

  const salir = (
    <Button variant="ghost" size="icon" onClick={cerrarSesion} aria-label="Cerrar sesión" title="Cerrar sesión" className="text-muted-foreground hover:text-foreground">
      <LogOut />
    </Button>
  );

  return (
    <div className="min-h-screen md:grid md:grid-cols-[248px_1fr]">
      <aside className="sticky top-0 z-30 flex flex-col border-b bg-sidebar md:h-screen md:border-b-0 md:border-r">
        <div className="flex h-14 items-center gap-2 border-b px-4 md:h-16">
          <div className="flex size-8 items-center justify-center rounded-xl bg-primary text-primary-foreground">
            <LifeBuoy className="size-4" aria-hidden />
          </div>
          <div className="leading-tight">
            <p className="text-sm font-bold">Mesa de Ayuda</p>
            <p className="text-xs text-muted-foreground">Soporte interno</p>
          </div>
          {/* En pantallas chicas el usuario va arriba; en escritorio, en el panel de abajo. */}
          <div className="ml-auto flex items-center gap-1 md:hidden">
            <BotonTema />
            <Avatar nombre={sesion.nombre} clave={sesion.usuario} enLinea />
            {salir}
          </div>
        </div>

        <nav aria-label="Principal" className="flex gap-1 overflow-x-auto px-3 py-2 md:flex-1 md:flex-col md:gap-4 md:py-4">
          {categorias.map((c) => (
            <div key={c.titulo} className="flex gap-1 md:flex-col md:gap-0.5">
              <p className="hidden px-2.5 pb-1 text-[11px] font-bold uppercase tracking-wide text-muted-foreground md:block">{c.titulo}</p>
              {c.items.map(enlace)}
            </div>
          ))}
        </nav>

        <div className="hidden items-center gap-2 bg-black/[0.04] px-2 py-2 dark:bg-black/20 md:flex">
          <Avatar nombre={sesion.nombre} clave={sesion.usuario} tamano="md" enLinea />
          <div className="min-w-0 flex-1 leading-tight">
            <p className="truncate text-sm font-semibold">{sesion.nombre}</p>
            <p className="truncate text-xs text-muted-foreground">
              @{sesion.usuario} · {ETIQUETA_ROL[sesion.rol]}
            </p>
          </div>
          <BotonTema />
          {salir}
        </div>
      </aside>

      <main className="mx-auto w-full max-w-6xl min-w-0 px-4 py-6 md:px-8 md:py-8">{children}</main>

      {aviso && (
        <div
          role="status"
          className="fixed bottom-4 right-4 z-50 flex max-w-sm items-center gap-2 rounded-lg border bg-popover px-4 py-3 text-sm text-popover-foreground shadow-lg animate-in fade-in-0 slide-in-from-bottom-2"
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
        <h1 className="text-2xl font-extrabold tracking-tight">{titulo}</h1>
        {descripcion && <p className="mt-1 text-sm text-muted-foreground">{descripcion}</p>}
      </div>
      {acciones && <div className="flex gap-2">{acciones}</div>}
    </div>
  );
}
