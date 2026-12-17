import { useState, type FormEvent } from "react";
import { AlertTriangle, Info, LifeBuoy } from "lucide-react";

import { Button } from "../components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "../components/ui/card";
import { Input } from "../components/ui/input";
import { Label } from "../components/ui/label";
import { Alert, AlertDescription } from "../components/ui/alert";
import { CONTRASENA_DEMO } from "../lib/datos";
import { useMesa } from "../lib/mesa";
import { navegar } from "../lib/rutas";
import { BotonTema } from "../components/tema";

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
    <div className="relative flex min-h-screen items-center justify-center bg-muted/40 p-4 dark:bg-background">
      <div className="absolute right-4 top-4">
        <BotonTema />
      </div>
      <div className="w-full max-w-sm space-y-6">
        <div className="flex flex-col items-center gap-2 text-center">
          <div className="flex size-11 items-center justify-center rounded-xl bg-primary text-primary-foreground shadow">
            <LifeBuoy className="size-5" aria-hidden />
          </div>
          <h1 className="text-xl font-semibold tracking-tight">Mesa de Ayuda</h1>
          <p className="text-sm text-muted-foreground">Ingresá para gestionar los tickets de soporte.</p>
        </div>

        <Card>
          <CardHeader>
            <CardTitle className="text-base">Iniciar sesión</CardTitle>
            <CardDescription>Usá tu usuario y contraseña de la Mesa de Ayuda.</CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={enviar} className="space-y-4" noValidate>
              {error && (
                <Alert variant="destructive">
                  <AlertTriangle />
                  <AlertDescription>{error}</AlertDescription>
                </Alert>
              )}
              <div className="space-y-2">
                <Label htmlFor="usuario">Usuario</Label>
                <Input
                  id="usuario"
                  autoComplete="username"
                  autoFocus
                  value={usuario}
                  onChange={(e) => setUsuario(e.target.value)}
                  aria-invalid={Boolean(error)}
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="contrasena">Contraseña</Label>
                <Input
                  id="contrasena"
                  type="password"
                  autoComplete="current-password"
                  value={contrasena}
                  onChange={(e) => setContrasena(e.target.value)}
                  aria-invalid={Boolean(error)}
                />
              </div>
              <Button type="submit" className="w-full" disabled={!usuario || !contrasena}>
                Ingresar
              </Button>
            </form>
          </CardContent>
        </Card>

        {/* Solo en el prototipo: accesos rápidos para recorrer los dos roles. */}
        <Alert variant="info">
          <Info />
          <AlertDescription>
            <p className="font-medium">Prototipo con datos ficticios</p>
            <p className="mt-1">Probá cada rol con un clic:</p>
            <div className="mt-2 flex flex-wrap gap-2">
              <Button type="button" size="sm" variant="outline" onClick={() => entrarComo("sofia")}>
                Sofía · Operaciones
              </Button>
              <Button type="button" size="sm" variant="outline" onClick={() => entrarComo("martin")}>
                Martín · Soporte
              </Button>
            </div>
            <p className="mt-2 text-xs">
              Contraseña: <code className="rounded bg-sky-100 dark:bg-sky-900/40 px-1">{CONTRASENA_DEMO}</code>
            </p>
          </AlertDescription>
        </Alert>
      </div>
    </div>
  );
}
