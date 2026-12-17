import { useEffect, useState, type ReactNode } from "react";
import {
  AlertTriangle,
  ArrowDown,
  ArrowLeft,
  ArrowUp,
  CheckCircle2,
  Clock,
  Info,
  Layers,
  MessageSquare,
  Pencil,
  PlusCircle,
  UserRound,
  Zap,
} from "lucide-react";

import { Button } from "../components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "../components/ui/card";
import { Label } from "../components/ui/label";
import { Textarea } from "../components/ui/textarea";
import { Alert, AlertDescription, AlertTitle } from "../components/ui/alert";
import { Separator } from "../components/ui/separator";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "../components/ui/select";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "../components/ui/dialog";
import { InsigniaEstado, InsigniaNivel, InsigniaPrioridad, InsigniaVencido } from "../components/insignias";
import { cn } from "../lib/utils";
import {
  ETIQUETA_PRIORIDAD,
  NIVEL_MAXIMO,
  PRIORIDADES,
  ahora,
  estaVencido,
  estado,
  fechaCorta,
  nivel,
  responsableActual,
  sumarHoras,
  textoVencimiento,
  type Prioridad,
  type Ticket,
} from "../lib/datos";
import { useMesa } from "../lib/mesa";
import { Enlace } from "../lib/rutas";

export function DetalleTicket({ id }: { id: string }) {
  const { tickets } = useMesa();
  const ticket = tickets.find((t) => t.id === id);

  if (!ticket) {
    return (
      <Card className="mx-auto max-w-md text-center">
        <CardHeader>
          <CardTitle>Mmm, no encontramos ese ticket</CardTitle>
          <CardDescription>Puede que el enlace esté mal o que el ticket no exista.</CardDescription>
        </CardHeader>
        <CardContent>
          <Button asChild variant="outline">
            <Enlace a="/tickets">Volver a tickets</Enlace>
          </Button>
        </CardContent>
      </Card>
    );
  }

  return <Detalle key={ticket.id} ticket={ticket} />;
}

function Detalle({ ticket }: { ticket: Ticket }) {
  const momento = ahora();
  const vencido = estaVencido(ticket, momento);
  const cerrado = estado(ticket) === "cerrado";
  const [cerrando, setCerrando] = useState(false);

  return (
    <div className="space-y-6">
      <div>
        <Enlace a="/tickets" className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground">
          <ArrowLeft className="size-4" aria-hidden />
          Tickets
        </Enlace>
        <div className="mt-3 flex flex-col gap-3">
          <p className="font-mono text-xs text-muted-foreground">
            #{ticket.numero} · {ticket.solicitante}
          </p>
          <h1 className="text-2xl font-extrabold tracking-tight">{ticket.titulo}</h1>
          <div className="flex flex-wrap gap-2">
            <InsigniaEstado estado={estado(ticket)} />
            <InsigniaPrioridad prioridad={ticket.prioridad} />
            <InsigniaNivel nivel={nivel(ticket)} />
            {vencido && <InsigniaVencido />}
          </div>
        </div>
      </div>

      <ProximoPaso ticket={ticket} alCerrar={() => setCerrando(true)} />

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="space-y-6 lg:col-span-2">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Descripción</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="whitespace-pre-line text-sm leading-relaxed">
                {ticket.descripcion ?? <span className="text-muted-foreground">Sin descripción.</span>}
              </p>
            </CardContent>
          </Card>

          <TarjetaRespuesta ticket={ticket} />
          <Historial ticket={ticket} />
        </div>

        <div className="space-y-6">
          <TarjetaDetalles ticket={ticket} />
          <TarjetaNivel ticket={ticket} />
          {cerrado ? <TarjetaCierre ticket={ticket} /> : <TarjetaCerrar ticket={ticket} abierto={cerrando} setAbierto={setCerrando} />}
        </div>
      </div>
    </div>
  );
}

// Lleva a un control de la pantalla y lo deja listo para usar.
function irA(id: string) {
  const elemento = document.getElementById(id);
  elemento?.scrollIntoView({ behavior: "smooth", block: "center" });
  elemento?.focus({ preventScroll: true });
}

// Le dice a la persona qué hacer ahora con el ticket y le da el botón para hacerlo.
function ProximoPaso({ ticket, alCerrar }: { ticket: Ticket; alCerrar: () => void }) {
  if (ticket.cierre) {
    return (
      <Alert variant="success">
        <CheckCircle2 />
        <AlertTitle>Ticket cerrado</AlertTitle>
        <AlertDescription>
          Se cerró como "{ticket.cierre.motivo}". Un ticket cerrado no se reabre ni se modifica.
        </AlertDescription>
      </Alert>
    );
  }
  if (ticket.respuesta) {
    return (
      <AvisoConAccion
        variante="info"
        icono={<Info />}
        titulo="Próximo paso: cerrar el ticket"
        texto="Ya tiene respuesta. Podés editarla o cerrar el ticket con un motivo."
        accion={
          <Button size="sm" onClick={alCerrar}>
            <CheckCircle2 />
            Cerrar ticket
          </Button>
        }
      />
    );
  }
  if (!responsableActual(ticket)) {
    return (
      <AvisoConAccion
        variante="warning"
        icono={<UserRound />}
        titulo="Próximo paso: asignar un responsable"
        texto="Para poder responder, primero asigná el ticket a una persona del equipo."
        accion={
          <Button size="sm" onClick={() => irA("responsable")}>
            <UserRound />
            Asignar responsable
          </Button>
        }
      />
    );
  }
  return (
    <AvisoConAccion
      variante="info"
      icono={<MessageSquare />}
      titulo="Próximo paso: responder"
      texto="Mientras no tenga respuesta podés reasignarlo, cambiar la prioridad o escalarlo de nivel."
      accion={
        <Button size="sm" onClick={() => irA("respuesta")}>
          <MessageSquare />
          Escribir respuesta
        </Button>
      }
    />
  );
}

function AvisoConAccion({
  variante,
  icono,
  titulo,
  texto,
  accion,
}: {
  variante: "info" | "warning";
  icono: ReactNode;
  titulo: string;
  texto: string;
  accion: ReactNode;
}) {
  return (
    <Alert variant={variante}>
      {icono}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <AlertTitle>{titulo}</AlertTitle>
          <AlertDescription>{texto}</AlertDescription>
        </div>
        <div className="shrink-0">{accion}</div>
      </div>
    </Alert>
  );
}

function Dato({ etiqueta, children }: { etiqueta: string; children: ReactNode }) {
  return (
    <div className="flex items-start justify-between gap-4 text-sm">
      <dt className="text-muted-foreground">{etiqueta}</dt>
      <dd className="text-right font-medium">{children}</dd>
    </div>
  );
}

function Ayuda({ children }: { children: ReactNode }) {
  return <p className="text-xs text-muted-foreground">{children}</p>;
}

function TarjetaDetalles({ ticket }: { ticket: Ticket }) {
  const { responsables, asignar, cambiarPrioridad, plazos, avisar } = useMesa();
  const respondido = Boolean(ticket.respuesta);
  const responsable = responsableActual(ticket);
  const momento = ahora();

  // Los cambios quedan pendientes hasta que la persona los guarda: así un clic de más no reasigna
  // ni recalcula el vencimiento.
  const [nuevoResponsable, setNuevoResponsable] = useState(responsable ?? "");
  const [nuevaPrioridad, setNuevaPrioridad] = useState<Prioridad>(ticket.prioridad);
  const [error, setError] = useState<string | null>(null);

  const cambiaResponsable = nuevoResponsable !== "" && nuevoResponsable !== (responsable ?? "");
  const cambiaPrioridad = nuevaPrioridad !== ticket.prioridad;
  const nuevoVencimiento = sumarHoras(ticket.creadoEn, plazos[nuevaPrioridad]);
  const quedaVencido = Date.parse(nuevoVencimiento) <= momento.getTime();

  function descartar() {
    setNuevoResponsable(responsable ?? "");
    setNuevaPrioridad(ticket.prioridad);
    setError(null);
  }

  function guardar() {
    const avisos: string[] = [];
    if (cambiaResponsable) {
      const fallo = asignar(ticket.id, nuevoResponsable);
      if (fallo) return setError(fallo);
      avisos.push(responsable ? `Reasignado a ${nuevoResponsable}` : `Asignado a ${nuevoResponsable}`);
    }
    if (cambiaPrioridad) {
      const fallo = cambiarPrioridad(ticket.id, nuevaPrioridad);
      if (fallo) return setError(fallo);
      avisos.push(`prioridad ${ETIQUETA_PRIORIDAD[nuevaPrioridad].toLowerCase()}`);
    }
    setError(null);
    const texto = avisos.join(", ");
    avisar(`¡Listo! ${texto.charAt(0).toUpperCase()}${texto.slice(1)}.`);
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base">Detalles</CardTitle>
      </CardHeader>
      <CardContent className="space-y-5">
        {error && (
          <Alert variant="destructive">
            <AlertTriangle />
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}

        <div className="space-y-2">
          <Label htmlFor="responsable">Responsable</Label>
          <Select value={nuevoResponsable} onValueChange={setNuevoResponsable} disabled={respondido}>
            <SelectTrigger id="responsable">
              <SelectValue placeholder="Elegí un responsable" />
            </SelectTrigger>
            <SelectContent>
              {responsables.map((r) => (
                <SelectItem key={r} value={r}>
                  {r}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
          <Ayuda>
            {respondido
              ? "No se puede reasignar: el ticket ya tiene respuesta."
              : "Podés reasignarlo mientras no tenga respuesta. Queda en el historial."}
          </Ayuda>
        </div>

        <div className="space-y-2">
          <Label htmlFor="prioridad">Prioridad</Label>
          <Select value={nuevaPrioridad} onValueChange={(v) => setNuevaPrioridad(v as Prioridad)} disabled={respondido}>
            <SelectTrigger id="prioridad">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              {PRIORIDADES.map((p) => (
                <SelectItem key={p} value={p}>
                  {ETIQUETA_PRIORIDAD[p]} · responder en {plazos[p]} h
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
          <Ayuda>
            {respondido
              ? "No se puede cambiar: el ticket ya tiene respuesta."
              : "Al cambiarla, el vencimiento se recalcula desde la creación."}
          </Ayuda>
        </div>

        {(cambiaResponsable || cambiaPrioridad) && (
          <div className="space-y-3 rounded-lg border border-primary/40 bg-primary/5 p-3" role="region" aria-label="Cambios sin guardar">
            <p className="text-sm font-medium">Cambios sin guardar</p>
            <ul className="list-disc space-y-1 pl-4 text-sm text-muted-foreground">
              {cambiaResponsable && (
                <li>
                  {responsable ? `Reasignar de ${responsable} a ${nuevoResponsable}.` : `Asignar a ${nuevoResponsable}.`}
                </li>
              )}
              {cambiaPrioridad && (
                <li>
                  Prioridad {ETIQUETA_PRIORIDAD[ticket.prioridad].toLowerCase()} → {ETIQUETA_PRIORIDAD[nuevaPrioridad].toLowerCase()}.
                  Vencería el {fechaCorta(nuevoVencimiento)}
                  {quedaVencido && <strong className="text-red-700 dark:text-red-300"> (ya vencido)</strong>}.
                </li>
              )}
            </ul>
            <div className="flex justify-end gap-2">
              <Button variant="ghost" size="sm" onClick={descartar}>
                Descartar
              </Button>
              <Button size="sm" onClick={guardar}>
                Guardar cambios
              </Button>
            </div>
          </div>
        )}

        <Separator />

        <dl className="space-y-3">
          <Dato etiqueta="Creado">{fechaCorta(ticket.creadoEn)}</Dato>
          <Dato etiqueta="Vence">{fechaCorta(ticket.venceEn)}</Dato>
          <Dato etiqueta="Plazo">
            <span className={cn(estaVencido(ticket, momento) && "text-red-700 dark:text-red-300")}>{textoVencimiento(ticket, momento)}</span>
          </Dato>
        </dl>
      </CardContent>
    </Card>
  );
}

function TarjetaRespuesta({ ticket }: { ticket: Ticket }) {
  const { responder, editarRespuesta, avisar } = useMesa();
  const [texto, setTexto] = useState("");
  const [editando, setEditando] = useState(false);
  const [confirmando, setConfirmando] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const cerrado = estado(ticket) === "cerrado";
  const sinResponsable = !responsableActual(ticket);

  function enviar() {
    const fallo = responder(ticket.id, texto);
    setError(fallo);
    setConfirmando(false);
    if (!fallo) {
      setTexto("");
      avisar("¡Respuesta enviada! Ya le llega al solicitante.");
    }
  }

  function guardarEdicion() {
    const fallo = editarRespuesta(ticket.id, texto);
    setError(fallo);
    if (!fallo) {
      setEditando(false);
      avisar("Respuesta actualizada. Guardamos la hora de la edición.");
    }
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-base">
          <MessageSquare className="size-4" aria-hidden />
          Respuesta
        </CardTitle>
        <CardDescription>Cada ticket admite una sola respuesta, que se puede editar hasta cerrarlo.</CardDescription>
      </CardHeader>
      <CardContent className="space-y-3">
        {error && (
          <Alert variant="destructive">
            <AlertTriangle />
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}

        {ticket.respuesta && !editando && (
          <>
            <div className="whitespace-pre-line rounded-r-lg border-l-4 border-primary bg-foreground/5 p-4 text-sm leading-relaxed">{ticket.respuesta.contenido}</div>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <p className="text-xs text-muted-foreground">
                Respondido el {fechaCorta(ticket.respuesta.respondidoEn)}
                {ticket.respuesta.editadoEn && ` · Editado el ${fechaCorta(ticket.respuesta.editadoEn)}`}
              </p>
              {cerrado ? (
                <Ayuda>El ticket está cerrado: la respuesta ya no se edita.</Ayuda>
              ) : (
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => {
                    setTexto(ticket.respuesta!.contenido);
                    setEditando(true);
                    setError(null);
                  }}
                >
                  <Pencil />
                  Editar
                </Button>
              )}
            </div>
          </>
        )}

        {ticket.respuesta && editando && (
          <>
            <Label htmlFor="edicion" className="sr-only">
              Editar respuesta
            </Label>
            <Textarea id="edicion" rows={5} value={texto} onChange={(e) => setTexto(e.target.value)} />
            <div className="flex justify-end gap-2">
              <Button variant="ghost" onClick={() => setEditando(false)}>
                Cancelar
              </Button>
              <Button onClick={guardarEdicion} disabled={!texto.trim()}>
                Guardar cambios
              </Button>
            </div>
          </>
        )}

        {!ticket.respuesta && (
          <>
            <Label htmlFor="respuesta" className="sr-only">
              Respuesta
            </Label>
            <Textarea
              id="respuesta"
              rows={5}
              placeholder={sinResponsable ? "Asigná un responsable para poder responder." : "Escribí la respuesta para el solicitante."}
              value={texto}
              onChange={(e) => setTexto(e.target.value)}
              disabled={sinResponsable}
            />
            <div className="flex items-center justify-between gap-2">
              <Ayuda>{sinResponsable ? "Primero se asigna, después se responde." : "Al responder ya no se puede reasignar ni escalar."}</Ayuda>
              <Button onClick={() => setConfirmando(true)} disabled={sinResponsable || !texto.trim()}>
                Enviar respuesta
              </Button>
            </div>
          </>
        )}
      </CardContent>

      <Dialog open={confirmando} onOpenChange={setConfirmando}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>¿Enviar la respuesta?</DialogTitle>
            <DialogDescription>
              Después ya no vas a poder reasignar el ticket, cambiar la prioridad ni el nivel. La respuesta se puede editar
              hasta que se cierre el ticket.
            </DialogDescription>
          </DialogHeader>
          <div className="max-h-48 overflow-y-auto whitespace-pre-line rounded-lg border bg-muted/40 p-3 text-sm">{texto}</div>
          <DialogFooter>
            <Button variant="ghost" onClick={() => setConfirmando(false)}>
              Seguir editando
            </Button>
            <Button onClick={enviar}>Enviar respuesta</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </Card>
  );
}

function TarjetaNivel({ ticket }: { ticket: Ticket }) {
  const { escalar, avisar } = useMesa();
  const actual = nivel(ticket);
  const respondido = Boolean(ticket.respuesta);
  // El cambio se conserva al cerrar, para que el título no cambie durante la animación de salida.
  const [cambio, setCambio] = useState({ nivel: actual + 1, subir: true });
  const [abierto, setAbierto] = useState(false);
  const [motivo, setMotivo] = useState("");
  const [error, setError] = useState<string | null>(null);

  function abrir(nivelDestino: number) {
    setCambio({ nivel: nivelDestino, subir: nivelDestino > actual });
    setMotivo("");
    setError(null);
    setAbierto(true);
  }

  function confirmar() {
    const fallo = escalar(ticket.id, cambio.nivel, motivo);
    setError(fallo);
    if (!fallo) {
      avisar(`Listo, el ticket pasó a nivel ${cambio.nivel}.`);
      setAbierto(false);
    }
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-base">
          <Layers className="size-4" aria-hidden />
          Nivel de atención
        </CardTitle>
        <CardDescription>Se sube o se baja de a un nivel, indicando el motivo.</CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <ol className="grid grid-cols-3 gap-2" aria-label={`Nivel actual: ${actual} de ${NIVEL_MAXIMO}`}>
          {[1, 2, 3].map((n) => (
            <li
              key={n}
              aria-current={n === actual ? "step" : undefined}
              className={cn(
                "rounded-md border px-2 py-2 text-center text-sm",
                n === actual ? "border-violet-300 dark:border-violet-800 bg-violet-50 dark:bg-violet-950/40 font-semibold text-violet-800 dark:text-violet-300" : "text-muted-foreground",
              )}
            >
              Nivel {n}
            </li>
          ))}
        </ol>
        <div className="grid grid-cols-2 gap-2">
          <Button variant="outline" disabled={respondido || actual <= 1} onClick={() => abrir(actual - 1)}>
            <ArrowDown />
            Bajar
          </Button>
          <Button disabled={respondido || actual >= NIVEL_MAXIMO} onClick={() => abrir(actual + 1)}>
            <ArrowUp />
            Escalar
          </Button>
        </div>
        <Ayuda>
          {respondido
            ? "No se puede cambiar el nivel: el ticket ya tiene respuesta."
            : actual >= NIVEL_MAXIMO
              ? "Está en el nivel más alto."
              : "Escalar no cambia el responsable, la prioridad ni el vencimiento."}
        </Ayuda>
      </CardContent>

      <Dialog open={abierto} onOpenChange={setAbierto}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>
              {cambio.subir ? `Escalar a nivel ${cambio.nivel}` : `Bajar a nivel ${cambio.nivel}`}
            </DialogTitle>
            <DialogDescription>
              El cambio queda en el historial con tu usuario, la fecha y hora, y el motivo.
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-2">
            <Label htmlFor="motivo-nivel">Motivo</Label>
            <Textarea
              id="motivo-nivel"
              rows={4}
              maxLength={2000}
              placeholder="Por ejemplo: requiere acceso al servidor de correo."
              value={motivo}
              onChange={(e) => setMotivo(e.target.value)}
              aria-invalid={Boolean(error)}
            />
            {error ? <p className="text-xs text-destructive">{error}</p> : <Ayuda>Obligatorio. Hasta 2000 caracteres.</Ayuda>}
          </div>
          <DialogFooter>
            <Button variant="ghost" onClick={() => setAbierto(false)}>
              Cancelar
            </Button>
            <Button onClick={confirmar} disabled={!motivo.trim()}>
              Confirmar
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </Card>
  );
}

function TarjetaCerrar({
  ticket,
  abierto,
  setAbierto,
}: {
  ticket: Ticket;
  abierto: boolean;
  setAbierto: (abierto: boolean) => void;
}) {
  const { motivosCierre, cerrar, avisar } = useMesa();
  const [motivo, setMotivo] = useState("");
  const [comentario, setComentario] = useState("");
  const [error, setError] = useState<string | null>(null);
  const respondido = Boolean(ticket.respuesta);

  useEffect(() => {
    if (!abierto) return;
    setMotivo("");
    setComentario("");
    setError(null);
  }, [abierto]);

  function confirmar() {
    const fallo = cerrar(ticket.id, motivo, comentario);
    setError(fallo);
    if (!fallo) {
      setAbierto(false);
      avisar("¡Ticket cerrado! Buen trabajo 🎉");
    }
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base">Cerrar ticket</CardTitle>
        <CardDescription>Se cierra con un motivo de la lista. Un ticket cerrado no se reabre.</CardDescription>
      </CardHeader>
      <CardContent className="space-y-3">
        <Button
          variant="outline"
          className="w-full"
          disabled={!respondido}
          onClick={() => setAbierto(true)}
        >
          <CheckCircle2 />
          Cerrar ticket
        </Button>
        {!respondido && <Ayuda>Solo se puede cerrar un ticket que ya tiene respuesta.</Ayuda>}
      </CardContent>

      <Dialog open={abierto} onOpenChange={setAbierto}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Cerrar ticket #{ticket.numero}</DialogTitle>
            <DialogDescription>Esta acción no se puede deshacer: el ticket no se podrá reabrir ni editar.</DialogDescription>
          </DialogHeader>
          <div className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="motivo-cierre">Motivo</Label>
              <Select value={motivo} onValueChange={setMotivo}>
                <SelectTrigger id="motivo-cierre" aria-invalid={Boolean(error)}>
                  <SelectValue placeholder="Elegí un motivo" />
                </SelectTrigger>
                <SelectContent>
                  {motivosCierre.map((m) => (
                    <SelectItem key={m} value={m}>
                      {m.charAt(0).toUpperCase() + m.slice(1)}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            <div className="space-y-2">
              <Label htmlFor="comentario-cierre">
                Comentario <span className="font-normal normal-case tracking-normal">(opcional)</span>
              </Label>
              <Textarea
                id="comentario-cierre"
                rows={3}
                maxLength={2000}
                value={comentario}
                onChange={(e) => setComentario(e.target.value)}
              />
            </div>
            {error && <p className="text-xs text-destructive">{error}</p>}
          </div>
          <DialogFooter>
            <Button variant="ghost" onClick={() => setAbierto(false)}>
              Cancelar
            </Button>
            <Button onClick={confirmar} disabled={!motivo}>
              Cerrar ticket
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </Card>
  );
}

function TarjetaCierre({ ticket }: { ticket: Ticket }) {
  const cierre = ticket.cierre!;
  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base">Cierre</CardTitle>
      </CardHeader>
      <CardContent>
        <dl className="space-y-3">
          <Dato etiqueta="Motivo">{cierre.motivo.charAt(0).toUpperCase() + cierre.motivo.slice(1)}</Dato>
          <Dato etiqueta="Cerrado">{fechaCorta(cierre.cerradoEn)}</Dato>
        </dl>
        {cierre.comentario && <p className="mt-4 rounded-lg border bg-muted/40 p-3 text-sm">{cierre.comentario}</p>}
      </CardContent>
    </Card>
  );
}

interface Evento {
  fecha: string;
  icono: typeof Clock;
  titulo: string;
  detalle?: string;
  destacado?: boolean;
}

function Historial({ ticket }: { ticket: Ticket }) {
  const eventos: Evento[] = [{ fecha: ticket.creadoEn, icono: PlusCircle, titulo: "Ticket creado", detalle: `Prioridad ${ETIQUETA_PRIORIDAD[ticket.prioridad].toLowerCase()}` }];

  ticket.asignaciones.forEach((a, i) =>
    eventos.push({ fecha: a.asignadoEn, icono: UserRound, titulo: i === 0 ? `Asignado a ${a.responsable}` : `Reasignado a ${a.responsable}` }),
  );
  ticket.escalamientos.forEach((e) =>
    eventos.push({
      fecha: e.escaladoEn,
      icono: e.usuario ? (e.nivelNuevo > e.nivelAnterior ? ArrowUp : ArrowDown) : Zap,
      titulo: `${e.nivelNuevo > e.nivelAnterior ? "Escalado" : "Bajado"} de nivel ${e.nivelAnterior} a ${e.nivelNuevo}`,
      detalle: e.usuario ? `${e.motivo} · por @${e.usuario}` : `${e.motivo} · automático`,
      destacado: !e.usuario,
    }),
  );
  if (ticket.respuesta) {
    eventos.push({ fecha: ticket.respuesta.respondidoEn, icono: MessageSquare, titulo: "Respondido" });
    if (ticket.respuesta.editadoEn) eventos.push({ fecha: ticket.respuesta.editadoEn, icono: Pencil, titulo: "Respuesta editada" });
  }
  if (ticket.cierre) {
    eventos.push({ fecha: ticket.cierre.cerradoEn, icono: CheckCircle2, titulo: "Cerrado", detalle: `Motivo: ${ticket.cierre.motivo}` });
  }
  eventos.sort((a, b) => Date.parse(a.fecha) - Date.parse(b.fecha));

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-base">
          <Clock className="size-4" aria-hidden />
          Historial
        </CardTitle>
      </CardHeader>
      <CardContent>
        <ol className="relative space-y-5 border-l pl-6">
          {eventos.map((e, i) => {
            const Icono = e.icono;
            return (
              <li key={i} className="relative">
                <span
                  className={cn(
                    "absolute -left-[35px] flex size-6 items-center justify-center rounded-full border bg-background",
                    e.destacado && "border-red-200 dark:border-red-900 bg-red-50 dark:bg-red-950/40 text-red-700 dark:text-red-300",
                  )}
                >
                  <Icono className="size-3" aria-hidden />
                </span>
                <p className="text-sm font-medium">{e.titulo}</p>
                {e.detalle && <p className="text-sm text-muted-foreground">{e.detalle}</p>}
                <p className="text-xs text-muted-foreground">{fechaCorta(e.fecha)}</p>
              </li>
            );
          })}
        </ol>
      </CardContent>
    </Card>
  );
}
