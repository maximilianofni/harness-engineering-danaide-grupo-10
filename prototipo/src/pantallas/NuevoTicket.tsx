import { useState, type FormEvent } from "react";
import { ArrowLeft } from "lucide-react";

import { Button } from "../components/ui/button";
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "../components/ui/card";
import { Input } from "../components/ui/input";
import { Label } from "../components/ui/label";
import { Textarea } from "../components/ui/textarea";
import { InsigniaPrioridad } from "../components/insignias";
import { cn } from "../lib/utils";
import { PRIORIDADES, type Prioridad } from "../lib/datos";
import { useMesa } from "../lib/mesa";
import { Enlace, navegar } from "../lib/rutas";

const CUANDO_USAR: Record<Prioridad, string> = {
  critica: "Detiene la operación de un área.",
  alta: "Impide trabajar a una persona.",
  media: "Molesta pero hay alternativa.",
  baja: "Pedido o consulta sin urgencia.",
};

export function NuevoTicket() {
  const { crearTicket, plazos, avisar } = useMesa();
  const [titulo, setTitulo] = useState("");
  const [descripcion, setDescripcion] = useState("");
  const [solicitante, setSolicitante] = useState("");
  const [prioridad, setPrioridad] = useState<Prioridad | null>(null);
  const [intento, setIntento] = useState(false);

  // MDA-1 y MDA-4: el título no puede estar en blanco y la prioridad es obligatoria.
  const errorTitulo = intento && !titulo.trim() ? "Escribí un título." : null;
  const errorPrioridad = intento && !prioridad ? "Elegí una prioridad." : null;

  function enviar(evento: FormEvent) {
    evento.preventDefault();
    setIntento(true);
    if (!titulo.trim() || !prioridad) return;
    const ticket = crearTicket({ titulo, descripcion, solicitante, prioridad });
    avisar(`¡Ticket #${ticket.numero} creado! Ya está en la lista.`);
    navegar(`/tickets/${ticket.id}`);
  }

  return (
    <div className="mx-auto max-w-2xl">
      <Enlace a="/tickets" className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground">
        <ArrowLeft className="size-4" aria-hidden />
        Tickets
      </Enlace>
      <h1 className="mt-3 text-2xl font-extrabold tracking-tight">Nuevo ticket</h1>
      <p className="mt-1 text-sm text-muted-foreground">El vencimiento se calcula con el plazo de la prioridad que elijas.</p>

      <form onSubmit={enviar} noValidate className="mt-6">
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Datos del pedido</CardTitle>
            <CardDescription>Los campos marcados con * son obligatorios.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-5">
            <div className="space-y-2">
              <Label htmlFor="titulo">Título *</Label>
              <Input
                id="titulo"
                placeholder="Por ejemplo: no puedo acceder al correo"
                value={titulo}
                onChange={(e) => setTitulo(e.target.value)}
                aria-invalid={Boolean(errorTitulo)}
                aria-describedby={errorTitulo ? "error-titulo" : undefined}
              />
              {errorTitulo && (
                <p id="error-titulo" className="text-xs text-destructive">
                  {errorTitulo}
                </p>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="solicitante">Área o persona que lo pide</Label>
              <Input id="solicitante" placeholder="Por ejemplo: Finanzas" value={solicitante} onChange={(e) => setSolicitante(e.target.value)} />
            </div>

            <div className="space-y-2">
              <Label htmlFor="descripcion">Descripción</Label>
              <Textarea
                id="descripcion"
                rows={4}
                placeholder="Qué pasa, desde cuándo y qué se intentó."
                value={descripcion}
                onChange={(e) => setDescripcion(e.target.value)}
              />
            </div>

            <fieldset className="space-y-2">
              <legend className="text-sm font-medium">Prioridad *</legend>
              <div role="radiogroup" aria-invalid={Boolean(errorPrioridad)} className="grid gap-2 sm:grid-cols-2">
                {PRIORIDADES.map((p) => (
                  <button
                    key={p}
                    type="button"
                    role="radio"
                    aria-checked={prioridad === p}
                    onClick={() => setPrioridad(p)}
                    className={cn(
                      "flex flex-col items-start gap-1.5 rounded-lg border p-3 text-left transition-colors hover:bg-foreground/5 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                      prioridad === p && "border-primary bg-primary/5 ring-1 ring-primary",
                      errorPrioridad && "border-destructive",
                    )}
                  >
                    <div className="flex w-full items-center justify-between">
                      <InsigniaPrioridad prioridad={p} />
                      <span className="text-xs font-medium text-muted-foreground">Responder en {plazos[p]} h</span>
                    </div>
                    <span className="text-xs text-muted-foreground">{CUANDO_USAR[p]}</span>
                  </button>
                ))}
              </div>
              {errorPrioridad && <p className="text-xs text-destructive">{errorPrioridad}</p>}
            </fieldset>
          </CardContent>
          <CardFooter className="justify-end gap-2 border-t pt-5">
            <Button type="button" variant="ghost" onClick={() => navegar("/tickets")}>
              Cancelar
            </Button>
            <Button type="submit">Crear ticket</Button>
          </CardFooter>
        </Card>
      </form>
    </div>
  );
}
