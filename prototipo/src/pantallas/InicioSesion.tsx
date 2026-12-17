import { useState, type FormEvent } from "react";
import { AlertTriangle, LifeBuoy } from "lucide-react";

import { Button } from "../components/ui/button";
import { Card, CardContent } from "../components/ui/card";
import { Input } from "../components/ui/input";
import { Label } from "../components/ui/label";
import { Alert, AlertDescription } from "../components/ui/alert";
import { Separator } from "../components/ui/separator";
import { Avatar } from "../components/avatar";
import { BotonTema } from "../components/tema";
import { CONTRASENA_DEMO } from "../lib/datos";
import { useMesa } from "../lib/mesa";
import { navegar } from "../lib/rutas";

export function InicioSesion() {
  const { iniciarSesion } = useMesa();
  const [usuario, setUsuario] = useState("");
  const [contrasena, setContrasena] = useState("");
  const [error, setError] = useState<string | null>(null);

  function enviar(evento: FormEvent) {
    evento.preventDefault();
    const fallo = iniciarSesion(usuario, contrasena);
    setError(fallo);
    if (!fallo) navegar("/tickets");
  }

  function entrarComo(nombre: string) {
    setUsuario(nombre);
    setContrasena(CONTRASENA_DEMO);
    setError(null);
  }

  return (
    <div className="relative flex min-h-screen items-center justify-center overflow-hidden bg-primary p-4">
      {/* Formas suaves de fondo: solo decoración. */}
      <div className="pointer-events-none absolute -left-24 -top-24 size-96 rounded-full bg-white/10 blur-3xl" aria-hidden />
      <div className="pointer-events-none absolute -bottom-32 -right-16 size-[28rem] rounded-full bg-indigo-950/30 blur-3xl" aria-hidden />
      <div className="pointer-events-none absolute right-1/4 top-16 size-40 rounded-full bg-fuchsia-400/20 blur-2xl" aria-hidden />

      <div className="absolute right-4 top-4">
        <BotonTema className="text-primary-foreground/80 hover:bg-white/10 hover:text-primary-foreground" />
      </div>

      <div className="relative w-full max-w-md space-y-6">
        <div className="flex items-center justify-center gap-2 text-primary-foreground">
          <div className="flex size-9 items-center justify-center rounded-xl bg-white/15">
            <LifeBuoy className="size-5" aria-hidden />
          </div>
          <span className="text-lg font-extrabold tracking-tight">Mesa de Ayuda</span>
        </div>

        <Card className="border-0 shadow-2xl">
          <CardContent className="space-y-6 p-8">
            <div className="space-y-1 text-center">
              <h1 className="text-2xl font-extrabold tracking-tight">¡Hola de nuevo!</h1>
              <p className="text-sm text-muted-foreground">Qué bueno verte. Entrá para ponerte al día con los tickets.</p>
            </div>

            <form onSubmit={enviar} className="space-y-4" noValidate>
              {error && (
                <Alert variant="destructive">
                  <AlertTriangle />
                  <AlertDescription>{error}</AlertDescription>
                </Alert>
              )}
              <div className="space-y-2">
                <Label htmlFor="usuario">
                  Usuario <span className="text-destructive">*</span>
                </Label>
                <Input
                  id="usuario"
                  autoComplete="username"
                  autoFocus
                  className="h-10"
                  value={usuario}
                  onChange={(e) => setUsuario(e.target.value)}
                  aria-invalid={Boolean(error)}
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="contrasena">
                  Contraseña <span className="text-destructive">*</span>
                </Label>
                <Input
                  id="contrasena"
                  type="password"
                  autoComplete="current-password"
                  className="h-10"
                  value={contrasena}
                  onChange={(e) => setContrasena(e.target.value)}
                  aria-invalid={Boolean(error)}
                />
              </div>
              <Button type="submit" className="h-11 w-full text-base" disabled={!usuario || !contrasena}>
                Ingresar
              </Button>
            </form>

            {/* Solo en el prototipo: accesos rápidos para recorrer los dos roles. */}
            <div className="space-y-3">
              <div className="flex items-center gap-3">
                <Separator className="flex-1" />
                <span className="text-[11px] font-bold uppercase tracking-wide text-muted-foreground">Probá el prototipo</span>
                <Separator className="flex-1" />
              </div>
              <div className="grid grid-cols-2 gap-2">
                {[
                  { usuario: "sofia", nombre: "Sofía", rol: "Operaciones" },
                  { usuario: "martin", nombre: "Martín", rol: "Soporte" },
                ].map((p) => (
                  <button
                    key={p.usuario}
                    type="button"
                    onClick={() => entrarComo(p.usuario)}
                    className="flex items-center gap-2 rounded-lg bg-foreground/5 p-2 text-left transition-colors hover:bg-foreground/10 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                  >
                    <Avatar nombre={p.nombre} clave={p.usuario} />
                    <span className="leading-tight">
                      <span className="block text-sm font-semibold">{p.nombre}</span>
                      <span className="block text-xs text-muted-foreground">{p.rol}</span>
                    </span>
                  </button>
                ))}
              </div>
              <p className="text-center text-xs text-muted-foreground">
                Datos ficticios. Contraseña: <code className="rounded bg-foreground/10 px-1 font-mono">{CONTRASENA_DEMO}</code>
              </p>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
