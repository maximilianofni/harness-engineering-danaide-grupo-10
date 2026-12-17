import { Lock } from "lucide-react";

import { Button } from "../components/ui/button";
import { Card, CardContent } from "../components/ui/card";
import { Enlace } from "../lib/rutas";

// Lo que ve soporte si abre una pantalla solo de operaciones (la API responde 403).
export function SinPermiso() {
  return (
    <Card className="mx-auto mt-10 max-w-md text-center">
      <CardContent className="flex flex-col items-center gap-3 p-8">
        <div className="flex size-12 items-center justify-center rounded-full bg-muted">
          <Lock className="size-5 text-muted-foreground" aria-hidden />
        </div>
        <h2 className="text-lg font-bold">Este lugar es solo para Operaciones</h2>
        <p className="text-sm text-muted-foreground">Tu rol no tiene acceso a esta sección. Si la necesitás, pedíselo a alguien de Operaciones.</p>
        <Button asChild className="mt-2">
          <Enlace a="/tickets">Volver a los tickets</Enlace>
        </Button>
      </CardContent>
    </Card>
  );
}
