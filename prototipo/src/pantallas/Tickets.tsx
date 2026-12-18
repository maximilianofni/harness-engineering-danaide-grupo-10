import { useMemo, useState } from "react";
import { AlertTriangle, ChevronRight, Inbox, PlusCircle, Search } from "lucide-react";

import { Button } from "../components/ui/button";
import { Card } from "../components/ui/card";
import { Input } from "../components/ui/input";
import { Alert, AlertDescription, AlertTitle } from "../components/ui/alert";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "../components/ui/select";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "../components/ui/table";
import { Tabs, TabsList, TabsTrigger } from "../components/ui/tabs";
import { Encabezado } from "../components/marco";
import { Avatar } from "../components/avatar";
import { InsigniaEstado, InsigniaNivel, InsigniaPrioridad } from "../components/insignias";
import { cn } from "../lib/utils";
import {
  ETIQUETA_PRIORIDAD,
  PRIORIDADES,
  ahora,
  estaVencido,
  estado,
  nivel,
  ordenarParaListado,
  responsableActual,
  textoVencimiento,
  type Prioridad,
  type Ticket,
} from "../lib/datos";
import { useMesa } from "../lib/mesa";
import { navegar } from "../lib/rutas";

type Vista = "abiertos" | "vencidos" | "todos";

export function Tickets() {
  const { tickets } = useMesa();
  const [vista, setVista] = useState<Vista>("abiertos");
  const [busqueda, setBusqueda] = useState("");
  const [prioridad, setPrioridad] = useState<"todas" | Prioridad>("todas");

  const momento = ahora();
  const urgentes = tickets.filter((t) => estaVencido(t, momento) && !t.respuesta);

  const visibles = useMemo(() => {
    const texto = busqueda.trim().toLowerCase();
    return ordenarParaListado(tickets, momento).filter((t) => {
      if (vista === "abiertos" && estado(t) !== "abierto") return false;
      if (vista === "vencidos" && !estaVencido(t, momento)) return false;
      if (prioridad !== "todas" && t.prioridad !== prioridad) return false;
      if (!texto) return true;
      return (
        t.titulo.toLowerCase().includes(texto) ||
        String(t.numero).includes(texto) ||
        t.solicitante.toLowerCase().includes(texto) ||
        (responsableActual(t) ?? "").includes(texto)
      );
    });
  }, [tickets, vista, busqueda, prioridad]); // eslint-disable-line react-hooks/exhaustive-deps

  const contar = (v: Vista) =>
    v === "abiertos"
      ? tickets.filter((t) => estado(t) === "abierto").length
      : v === "vencidos"
        ? tickets.filter((t) => estaVencido(t, momento)).length
        : tickets.length;

  return (
    <>
      <Encabezado
        titulo="Tickets"
        descripcion="Los vencidos sin respuesta aparecen primero, del más atrasado al menos atrasado."
        acciones={
          <Button onClick={() => navegar("/tickets/nuevo")}>
            <PlusCircle />
            Nuevo ticket
          </Button>
        }
      />

      {urgentes.length > 0 && (
        <Alert variant="destructive" className="mb-6">
          <AlertTriangle />
          <AlertTitle>
            {urgentes.length === 1 ? "1 ticket vencido sin respuesta" : `${urgentes.length} tickets vencidos sin respuesta`}
          </AlertTitle>
          <AlertDescription>Están arriba de la lista. El sistema los escaló un nivel cuando vencieron.</AlertDescription>
        </Alert>
      )}

      <div className="mb-4 flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
        <Tabs value={vista} onValueChange={(v) => setVista(v as Vista)}>
          <TabsList>
            {(["abiertos", "vencidos", "todos"] as Vista[]).map((v) => (
              <TabsTrigger key={v} value={v}>
                {v === "abiertos" ? "Abiertos" : v === "vencidos" ? "Vencidos" : "Todos"}
                <span
                  className={cn(
                    "rounded-full px-1.5 text-xs font-semibold tabular-nums",
                    // Rojo solo mientras haya vencidos sin responder; si ya se respondieron todos, gris como las demás.
                    v === "vencidos" && urgentes.length > 0 ? "bg-destructive text-destructive-foreground" : "bg-foreground/10",
                  )}
                >
                  {contar(v)}
                </span>
              </TabsTrigger>
            ))}
          </TabsList>
        </Tabs>
        <div className="flex flex-col gap-2 sm:flex-row">
          <div className="relative sm:w-72">
            <Search className="pointer-events-none absolute left-2.5 top-2.5 size-4 text-muted-foreground" aria-hidden />
            <Input
              placeholder="Buscar por título, número, solicitante o responsable"
              aria-label="Buscar tickets"
              className="pl-8"
              value={busqueda}
              onChange={(e) => setBusqueda(e.target.value)}
            />
          </div>
          <Select value={prioridad} onValueChange={(v) => setPrioridad(v as "todas" | Prioridad)}>
            <SelectTrigger className="sm:w-44" aria-label="Filtrar por prioridad">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="todas">Todas las prioridades</SelectItem>
              {PRIORIDADES.map((p) => (
                <SelectItem key={p} value={p}>
                  {ETIQUETA_PRIORIDAD[p]}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
      </div>

      <Card className="overflow-hidden">
        {visibles.length === 0 ? (
          <div className="flex flex-col items-center gap-2 px-6 py-16 text-center">
            {vista === "vencidos" && !busqueda && prioridad === "todas" ? (
              <>
                <span className="text-4xl" aria-hidden>🎉</span>
                <p className="font-bold">¡Nada vencido!</p>
                <p className="text-sm text-muted-foreground">El equipo está al día. Seguí así.</p>
              </>
            ) : (
              <>
                <Inbox className="size-8 text-muted-foreground" aria-hidden />
                <p className="font-bold">No encontramos tickets</p>
                <p className="text-sm text-muted-foreground">Probá con otra pestaña, otra prioridad u otra búsqueda.</p>
              </>
            )}
          </div>
        ) : (
          <>
          {/* En pantallas chicas, tarjetas: se leen sin desplazarse de costado. */}
          <ul className="divide-y md:hidden">
            {visibles.map((t) => {
              const vencido = estaVencido(t, momento);
              const urgente = vencido && !t.respuesta;
              return (
                <li key={t.id}>
                  <a
                    href={`#/tickets/${t.id}`}
                    className={cn(
                      "block space-y-2 p-4 transition-colors active:bg-muted/60",
                      urgente && "bg-red-50/60 dark:bg-red-950/30",
                    )}
                  >
                    <div className="flex items-start justify-between gap-3">
                      <p className="font-medium leading-snug">{t.titulo}</p>
                      <span className="shrink-0 font-mono text-xs text-muted-foreground">#{t.numero}</span>
                    </div>
                    <p className="text-xs text-muted-foreground">
                      <Responsable ticket={t} solicitante />
                    </p>
                    <div className="flex flex-wrap items-center gap-2">
                      <InsigniaPrioridad prioridad={t.prioridad} />
                      {nivel(t) > 1 && <InsigniaNivel nivel={nivel(t)} />}
                      {estado(t) === "cerrado" && <InsigniaEstado estado="cerrado" />}
                    </div>
                    <p className={cn("text-xs", vencido ? "text-red-700 dark:text-red-300" : "text-muted-foreground", urgente && "font-semibold")}>
                      {textoVencimiento(t, momento)}
                    </p>
                  </a>
                </li>
              );
            })}
          </ul>
          <div className="hidden md:block">
          <Table>
            <TableHeader>
              <TableRow className="hover:bg-transparent">
                <TableHead className="w-20">N.º</TableHead>
                <TableHead>Ticket</TableHead>
                <TableHead>Prioridad</TableHead>
                <TableHead>Nivel</TableHead>
                <TableHead>Estado</TableHead>
                <TableHead>Plazo</TableHead>
                <TableHead className="w-8">
                  <span className="sr-only">Abrir</span>
                </TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {visibles.map((t) => {
                const vencido = estaVencido(t, momento);
                const urgente = vencido && !t.respuesta;
                return (
                  <TableRow
                    key={t.id}
                    className={cn("cursor-pointer", urgente && "bg-red-50/60 dark:bg-red-950/30 hover:bg-red-50 dark:hover:bg-red-950/40")}
                    onClick={() => navegar(`/tickets/${t.id}`)}
                  >
                    <TableCell className="font-mono text-xs text-muted-foreground">#{t.numero}</TableCell>
                    <TableCell className="min-w-64">
                      <a
                        href={`#/tickets/${t.id}`}
                        className="font-medium hover:underline"
                        onClick={(e) => e.stopPropagation()}
                      >
                        {t.titulo}
                      </a>
                      <p className="mt-0.5 text-xs text-muted-foreground">
                        <Responsable ticket={t} solicitante />
                      </p>
                    </TableCell>
                    <TableCell>
                      <InsigniaPrioridad prioridad={t.prioridad} />
                    </TableCell>
                    <TableCell>
                      <InsigniaNivel nivel={nivel(t)} />
                    </TableCell>
                    <TableCell>
                      <InsigniaEstado estado={estado(t)} />
                    </TableCell>
                    <TableCell className="min-w-44">
                      {/* Una sola línea, centrada como los badges de Estado y Nivel; el rojo marca el vencido. */}
                      <span
                        className={cn(
                          "whitespace-nowrap text-sm",
                          vencido ? "text-red-700 dark:text-red-300" : "text-muted-foreground",
                          urgente && "font-semibold",
                        )}
                      >
                        {textoVencimiento(t, momento)}
                      </span>
                    </TableCell>
                    <TableCell>
                      <ChevronRight className="size-4 text-muted-foreground" aria-hidden />
                    </TableCell>
                  </TableRow>
                );
              })}
            </TableBody>
          </Table>
          </div>
          </>
        )}
      </Card>
    </>
  );
}

// Solicitante y responsable en una línea, con el avatar de quien lo tiene asignado.
function Responsable({ ticket, solicitante = false }: { ticket: Ticket; solicitante?: boolean }) {
  const responsable = responsableActual(ticket);
  return (
    <span className="inline-flex flex-wrap items-center gap-1.5">
      {solicitante && <span>{ticket.solicitante} ·</span>}
      {responsable ? (
        <span className="inline-flex items-center gap-1">
          <Avatar nombre={responsable} tamano="xs" />
          {responsable}
        </span>
      ) : (
        <span className="italic">Sin responsable</span>
      )}
    </span>
  );
}
