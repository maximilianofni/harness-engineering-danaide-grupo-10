import { useState, type ReactNode } from "react";
import { AlertTriangle, CalendarRange, CheckCircle2, Inbox, Layers, Timer, Zap } from "lucide-react";

import { Button } from "../components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "../components/ui/card";
import { Input } from "../components/ui/input";
import { Label } from "../components/ui/label";
import { Alert, AlertDescription } from "../components/ui/alert";
import { Progress } from "../components/ui/progress";
import { Table, TableBody, TableCell, TableFooter, TableHead, TableHeader, TableRow } from "../components/ui/table";
import { Encabezado } from "../components/marco";
import { InsigniaPrioridad } from "../components/insignias";
import { cn } from "../lib/utils";
import { PRIORIDADES, ahora, estaVencido, estado, nivel, responsableActual, type Ticket } from "../lib/datos";
import { useMesa } from "../lib/mesa";

// Cálculos de MDA-7, iguales a los de la API.
interface Cumplimiento {
  aTiempo: number;
  tarde: number;
  vencidosSinRespuesta: number;
  porcentaje: number | null;
  promedioHoras: number | null;
}

function cumplimiento(tickets: Ticket[], momento: Date): Cumplimiento {
  let aTiempo = 0;
  let tarde = 0;
  let vencidosSinRespuesta = 0;
  const horas: number[] = [];
  for (const t of tickets) {
    if (t.respuesta) {
      if (Date.parse(t.respuesta.respondidoEn) <= Date.parse(t.venceEn)) aTiempo += 1;
      else tarde += 1;
      horas.push((Date.parse(t.respuesta.respondidoEn) - Date.parse(t.creadoEn)) / 3_600_000);
    } else if (estaVencido(t, momento)) {
      vencidosSinRespuesta += 1;
    }
  }
  const medidos = aTiempo + tarde + vencidosSinRespuesta;
  return {
    aTiempo,
    tarde,
    vencidosSinRespuesta,
    porcentaje: medidos ? Math.round((aTiempo / medidos) * 1000) / 10 : null,
    promedioHoras: horas.length ? Math.round((horas.reduce((a, b) => a + b, 0) / horas.length) * 10) / 10 : null,
  };
}

// Meta de cumplimiento del SLA: es una propuesta del prototipo, la tiene que definir el negocio.
const META_CUMPLIMIENTO = 80;

// Fecha UTC (aaaa-mm-dd) corrida en días, para los atajos de período.
function diaUtc(base: Date, dias = 0): string {
  return new Date(base.getTime() + dias * 86_400_000).toISOString().slice(0, 10);
}

function enPeriodo(ticket: Ticket, desde: string, hasta: string): boolean {
  // Día de creación en UTC, con las dos fechas inclusivas (D3 de MDA-7).
  const dia = ticket.creadoEn.slice(0, 10);
  return (!desde || dia >= desde) && (!hasta || dia <= hasta);
}

export function Reportes() {
  const { tickets, motivosCierre, responsables } = useMesa();
  const [desde, setDesde] = useState("");
  const [hasta, setHasta] = useState("");
  const periodoInvalido = Boolean(desde && hasta && desde > hasta);

  const momento = ahora();
  const delPeriodo = periodoInvalido ? [] : tickets.filter((t) => enPeriodo(t, desde, hasta));
  const cerrados = delPeriodo.filter((t) => estado(t) === "cerrado").length;
  const sla = cumplimiento(delPeriodo, momento);

  const usados = new Map<string, number>();
  delPeriodo.forEach((t) => t.cierre && usados.set(t.cierre.motivo, (usados.get(t.cierre.motivo) ?? 0) + 1));
  const motivos = [...motivosCierre, ...[...usados.keys()].filter((m) => !motivosCierre.includes(m)).sort()];
  const maximoMotivo = Math.max(1, ...motivos.map((m) => usados.get(m) ?? 0));

  const escalamientos = delPeriodo.flatMap((t) => t.escalamientos);
  const automaticos = escalamientos.filter((e) => e.usuario === null).length;

  const abiertos = delPeriodo.filter((t) => estado(t) === "abierto");
  const carga = (lista: Ticket[]) => ({ abiertos: lista.length, vencidos: lista.filter((t) => estaVencido(t, momento)).length });
  const otrosResponsables = [...new Set(abiertos.map(responsableActual).filter((r): r is string => Boolean(r)))]
    .filter((r) => !responsables.includes(r))
    .sort();

  return (
    <>
      <Encabezado titulo="Reportes" descripcion="Calculados al momento con los datos actuales." />

      <Card className="mb-6">
        <CardContent className="flex flex-col gap-4 p-5 lg:flex-row lg:items-end">
          <div className="flex items-center gap-2 text-sm font-medium lg:mb-2">
            <CalendarRange className="size-4 text-muted-foreground" aria-hidden />
            Período de creación
          </div>
          <div className="grid flex-1 gap-3 sm:grid-cols-2 lg:max-w-md">
            <div className="space-y-1.5">
              <Label htmlFor="desde">Desde</Label>
              <Input id="desde" type="date" value={desde} onChange={(e) => setDesde(e.target.value)} aria-invalid={periodoInvalido} />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="hasta">Hasta</Label>
              <Input id="hasta" type="date" value={hasta} onChange={(e) => setHasta(e.target.value)} aria-invalid={periodoInvalido} />
            </div>
          </div>
          <div className="flex flex-wrap gap-2" role="group" aria-label="Atajos de período">
            {[
              { texto: "Últimos 7 días", desde: diaUtc(momento, -6), hasta: diaUtc(momento) },
              { texto: "Este mes", desde: `${diaUtc(momento).slice(0, 7)}-01`, hasta: diaUtc(momento) },
              { texto: "Todo", desde: "", hasta: "" },
            ].map((atajo) => {
              const elegido = desde === atajo.desde && hasta === atajo.hasta;
              return (
                <Button
                  key={atajo.texto}
                  size="sm"
                  variant={elegido ? "secondary" : "outline"}
                  aria-pressed={elegido}
                  onClick={() => {
                    setDesde(atajo.desde);
                    setHasta(atajo.hasta);
                  }}
                >
                  {atajo.texto}
                </Button>
              );
            })}
          </div>
        </CardContent>
      </Card>

      {periodoInvalido && (
        <Alert variant="destructive" className="mb-6">
          <AlertTriangle />
          <AlertDescription>La fecha desde no puede ser posterior a la fecha hasta.</AlertDescription>
        </Alert>
      )}

      <div className="mb-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Indicador titulo="Tickets" valor={delPeriodo.length} icono={Inbox} />
        <Indicador titulo="Abiertos" valor={delPeriodo.length - cerrados} icono={Timer} />
        <Indicador titulo="Cerrados" valor={cerrados} icono={CheckCircle2} />
        <Indicador
          titulo="Cumplimiento del SLA"
          valor={sla.porcentaje === null ? "—" : `${sla.porcentaje.toLocaleString("es-AR")} %`}
          icono={AlertTriangle}
          alerta={sla.porcentaje !== null && sla.porcentaje < META_CUMPLIMIENTO}
          nota={`Meta propuesta: ${META_CUMPLIMIENTO} %`}
        />
      </div>

      <Card className="mb-6">
        <CardHeader>
          <CardTitle className="text-base">Cumplimiento del SLA por prioridad</CardTitle>
          <CardDescription>
            Cumplimiento = a tiempo ÷ (a tiempo + tarde + vencidos sin respuesta). Los que siguen en plazo no cuentan todavía.
            En verde, desde la meta propuesta del {META_CUMPLIMIENTO} % (a definir por el negocio).
          </CardDescription>
        </CardHeader>
        <CardContent className="p-0">
          <Table>
            <TableHeader>
              <TableRow className="hover:bg-transparent">
                <TableHead className="pl-5">Prioridad</TableHead>
                <TableHead className="text-right">A tiempo</TableHead>
                <TableHead className="text-right">Tarde</TableHead>
                <TableHead className="text-right">Vencidos sin respuesta</TableHead>
                <TableHead className="min-w-40">Cumplimiento</TableHead>
                <TableHead className="pr-5 text-right">Promedio de respuesta</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {PRIORIDADES.map((p) => (
                <FilaSla
                  key={p}
                  etiqueta={<InsigniaPrioridad prioridad={p} />}
                  datos={cumplimiento(delPeriodo.filter((t) => t.prioridad === p), momento)}
                />
              ))}
            </TableBody>
            <TableFooter>
              <FilaSla etiqueta={<span className="font-semibold">Total</span>} datos={sla} />
            </TableFooter>
          </Table>
        </CardContent>
      </Card>

      <div className="mb-6 grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Motivos de cierre</CardTitle>
            <CardDescription>Tickets cerrados con cada motivo.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            {motivos.map((m) => {
              const cantidad = usados.get(m) ?? 0;
              return (
                <div key={m} className="space-y-1">
                  <div className="flex justify-between text-sm">
                    <span>{m.charAt(0).toUpperCase() + m.slice(1)}</span>
                    <span className="font-medium tabular-nums">{cantidad}</span>
                  </div>
                  <Progress value={(cantidad / maximoMotivo) * 100} />
                </div>
              );
            })}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-base">Escalamientos</CardTitle>
            <CardDescription>Nivel actual de los tickets y cambios de nivel registrados.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-5">
            <div className="grid grid-cols-3 gap-3">
              {[1, 2, 3].map((n) => (
                <div key={n} className="rounded-lg border p-3 text-center">
                  <p className="flex items-center justify-center gap-1 text-xs text-muted-foreground">
                    <Layers className="size-3" aria-hidden />
                    Nivel {n}
                  </p>
                  <p className="mt-1 text-2xl font-semibold tabular-nums">{delPeriodo.filter((t) => nivel(t) === n).length}</p>
                </div>
              ))}
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div className="rounded-lg bg-muted/60 p-3">
                <p className="text-xs text-muted-foreground">Manuales</p>
                <p className="text-xl font-semibold tabular-nums">{escalamientos.length - automaticos}</p>
              </div>
              <div className="rounded-lg bg-red-50 dark:bg-red-950/40 p-3 text-red-900 dark:text-red-200">
                <p className="flex items-center gap-1 text-xs">
                  <Zap className="size-3" aria-hidden />
                  Automáticos por SLA vencido
                </p>
                <p className="text-xl font-semibold tabular-nums">{automaticos}</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Carga por responsable</CardTitle>
          <CardDescription>Tickets abiertos asignados a cada persona y cuántos están vencidos.</CardDescription>
        </CardHeader>
        <CardContent className="p-0">
          <Table>
            <TableHeader>
              <TableRow className="hover:bg-transparent">
                <TableHead className="pl-5">Responsable</TableHead>
                <TableHead className="text-right">Abiertos</TableHead>
                <TableHead className="pr-5 text-right">Vencidos</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {[...responsables, ...otrosResponsables].map((r) => (
                <FilaCarga key={r} etiqueta={r} datos={carga(abiertos.filter((t) => responsableActual(t) === r))} />
              ))}
            </TableBody>
            <TableFooter>
              <FilaCarga etiqueta="Sin responsable" datos={carga(abiertos.filter((t) => !responsableActual(t)))} />
            </TableFooter>
          </Table>
        </CardContent>
      </Card>
    </>
  );
}

function Indicador({
  titulo,
  valor,
  icono: Icono,
  alerta = false,
  nota,
}: {
  titulo: string;
  valor: ReactNode;
  icono: typeof Inbox;
  alerta?: boolean;
  nota?: string;
}) {
  return (
    <Card>
      <CardContent className="p-5">
        <div className="flex items-center justify-between">
          <p className="text-sm text-muted-foreground">{titulo}</p>
          <Icono className={cn("size-4 text-muted-foreground", alerta && "text-red-600 dark:text-red-400")} aria-hidden />
        </div>
        <p className={cn("mt-2 text-3xl font-semibold tabular-nums", alerta && "text-red-700 dark:text-red-300")}>{valor}</p>
        {nota && <p className="mt-1 text-xs text-muted-foreground">{nota}</p>}
      </CardContent>
    </Card>
  );
}

function FilaSla({ etiqueta, datos }: { etiqueta: ReactNode; datos: Cumplimiento }) {
  return (
    <TableRow className="hover:bg-transparent">
      <TableCell className="pl-5">{etiqueta}</TableCell>
      <TableCell className="text-right tabular-nums">{datos.aTiempo}</TableCell>
      <TableCell className="text-right tabular-nums">{datos.tarde}</TableCell>
      <TableCell className={cn("text-right tabular-nums", datos.vencidosSinRespuesta > 0 && "font-semibold text-red-700 dark:text-red-300")}>
        {datos.vencidosSinRespuesta}
      </TableCell>
      <TableCell>
        {datos.porcentaje === null ? (
          <span className="text-sm text-muted-foreground">Sin datos</span>
        ) : (
          <div className="flex items-center gap-2">
            <Progress
              value={datos.porcentaje}
              className="w-24"
              indicatorClassName={datos.porcentaje >= META_CUMPLIMIENTO ? "bg-emerald-500" : "bg-red-500"}
            />
            <span className="text-sm tabular-nums">{datos.porcentaje.toLocaleString("es-AR")} %</span>
          </div>
        )}
      </TableCell>
      <TableCell className="pr-5 text-right tabular-nums">
        {datos.promedioHoras === null ? <span className="text-muted-foreground">—</span> : `${datos.promedioHoras.toLocaleString("es-AR")} h`}
      </TableCell>
    </TableRow>
  );
}

function FilaCarga({ etiqueta, datos }: { etiqueta: string; datos: { abiertos: number; vencidos: number } }) {
  return (
    <TableRow className="hover:bg-transparent">
      <TableCell className="pl-5 font-medium">{etiqueta}</TableCell>
      <TableCell className="text-right tabular-nums">{datos.abiertos}</TableCell>
      <TableCell className={cn("pr-5 text-right tabular-nums", datos.vencidos > 0 && "font-semibold text-red-700 dark:text-red-300")}>
        {datos.vencidos}
      </TableCell>
    </TableRow>
  );
}
