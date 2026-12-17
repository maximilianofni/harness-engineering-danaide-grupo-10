import { useState } from "react";
import { AlertTriangle, Info, Lock, Save } from "lucide-react";

import { Button } from "../components/ui/button";
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "../components/ui/card";
import { Input } from "../components/ui/input";
import { Alert, AlertDescription } from "../components/ui/alert";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "../components/ui/table";
import { Encabezado } from "../components/marco";
import { InsigniaPrioridad } from "../components/insignias";
import { PLAZOS_POR_DEFECTO, PRIORIDADES, type Prioridad } from "../lib/datos";
import { useMesa } from "../lib/mesa";

export function Plazos() {
  const { sesion, plazos, modificarPlazos, avisar } = useMesa();
  const puedeEditar = sesion?.rol === "operaciones";
  const [borrador, setBorrador] = useState<Record<Prioridad, string>>(() => aTexto(plazos));
  const [error, setError] = useState<string | null>(null);

  const numeros = Object.fromEntries(PRIORIDADES.map((p) => [p, Number(borrador[p])])) as Record<Prioridad, number>;
  const hayCambios = PRIORIDADES.some((p) => numeros[p] !== plazos[p]);
  const invalido = (p: Prioridad) => !/^\d+$/.test(borrador[p]) || numeros[p] <= 0;

  function guardar() {
    const fallo = modificarPlazos(numeros);
    setError(fallo);
    if (!fallo) avisar("Plazos guardados. Se aplican a los tickets nuevos y a los cambios de prioridad.");
  }

  return (
    <div className="mx-auto max-w-3xl">
      <Encabezado
        titulo="Plazos de SLA"
        descripcion="Horas corridas para responder un ticket según su prioridad."
      />

      {!puedeEditar && (
        <Alert variant="info" className="mb-6">
          <Lock />
          <AlertDescription>Podés consultar los plazos. Solo operaciones puede modificarlos.</AlertDescription>
        </Alert>
      )}

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Plazo por prioridad</CardTitle>
          <CardDescription>Entre paréntesis, el valor por defecto.</CardDescription>
        </CardHeader>
        <CardContent className="p-0">
          <Table>
            <TableHeader>
              <TableRow className="hover:bg-transparent">
                <TableHead className="pl-5">Prioridad</TableHead>
                <TableHead>Plazo para responder</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {PRIORIDADES.map((p) => (
                <TableRow key={p} className="hover:bg-transparent">
                  <TableCell className="pl-5">
                    <InsigniaPrioridad prioridad={p} />
                  </TableCell>
                  <TableCell>
                    {puedeEditar ? (
                      <div className="flex items-center gap-2">
                        <Input
                          type="number"
                          min={1}
                          step={1}
                          inputMode="numeric"
                          className="w-24"
                          aria-label={`Horas para prioridad ${p}`}
                          aria-invalid={invalido(p)}
                          value={borrador[p]}
                          onChange={(e) => setBorrador({ ...borrador, [p]: e.target.value })}
                        />
                        <span className="text-sm text-muted-foreground">horas ({PLAZOS_POR_DEFECTO[p]} h)</span>
                      </div>
                    ) : (
                      <span className="text-sm">
                        <span className="font-medium">{plazos[p]} horas</span>{" "}
                        <span className="text-muted-foreground">({PLAZOS_POR_DEFECTO[p]} h)</span>
                      </span>
                    )}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
        {puedeEditar && (
          <CardFooter className="flex-col items-stretch gap-3 border-t pt-5 sm:flex-row sm:items-center sm:justify-between">
            <p className="flex items-start gap-2 text-xs text-muted-foreground">
              <Info className="mt-0.5 size-3.5 shrink-0" aria-hidden />
              Los vencimientos ya calculados no cambian.
            </p>
            <div className="flex justify-end gap-2">
              <Button variant="ghost" disabled={!hayCambios} onClick={() => setBorrador(aTexto(plazos))}>
                Descartar
              </Button>
              <Button disabled={!hayCambios || PRIORIDADES.some(invalido)} onClick={guardar}>
                <Save />
                Guardar
              </Button>
            </div>
          </CardFooter>
        )}
      </Card>

      {error && (
        <Alert variant="destructive" className="mt-4">
          <AlertTriangle />
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}
    </div>
  );
}

function aTexto(plazos: Record<Prioridad, number>): Record<Prioridad, string> {
  return Object.fromEntries(PRIORIDADES.map((p) => [p, String(plazos[p])])) as Record<Prioridad, string>;
}
