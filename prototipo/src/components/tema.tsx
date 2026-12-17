import { useEffect, useState } from "react";
import { Moon, Sun } from "lucide-react";

import { Button } from "./ui/button";
import { cn } from "../lib/utils";

type Tema = "claro" | "oscuro";
const CLAVE = "mesa-tema";

function temaInicial(): Tema {
  return document.documentElement.classList.contains("dark") ? "oscuro" : "claro";
}

// Botón para alternar entre modo claro y oscuro. La elección se guarda en el navegador.
export function BotonTema({ className }: { className?: string }) {
  const [tema, setTema] = useState<Tema>(temaInicial);

  useEffect(() => {
    document.documentElement.classList.toggle("dark", tema === "oscuro");
    try {
      localStorage.setItem(CLAVE, tema);
    } catch {
      // Sin almacenamiento disponible: el modo vale solo para esta visita.
    }
  }, [tema]);

  const siguiente = tema === "oscuro" ? "claro" : "oscuro";
  return (
    <Button
      variant="ghost"
      size="icon"
      className={cn("text-muted-foreground hover:text-foreground", className)}
      onClick={() => setTema(siguiente)}
      aria-label={`Cambiar a modo ${siguiente}`}
      title={`Cambiar a modo ${siguiente}`}
    >
      {tema === "oscuro" ? <Sun /> : <Moon />}
    </Button>
  );
}
