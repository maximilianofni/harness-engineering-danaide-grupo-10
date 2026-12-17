import { useState, type FormEvent } from "react";
import { AlertTriangle, UserPlus } from "lucide-react";

import { Button } from "../components/ui/button";
import { Badge } from "../components/ui/badge";
import { Card } from "../components/ui/card";
import { Input } from "../components/ui/input";
import { Label } from "../components/ui/label";
import { Alert, AlertDescription } from "../components/ui/alert";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "../components/ui/select";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "../components/ui/table";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "../components/ui/dialog";
import { Encabezado } from "../components/marco";
import { cn } from "../lib/utils";
import { ETIQUETA_ROL, type Rol, type Usuario } from "../lib/datos";
import { useMesa } from "../lib/mesa";
import { Avatar } from "../components/avatar";

export function Usuarios() {
  const { usuarios, sesion } = useMesa();
  const [alta, setAlta] = useState(false);
  const [aDesactivar, setADesactivar] = useState<Usuario | null>(null);

  return (
    <>
      <Encabezado
        titulo="Usuarios"
        descripcion="Los usuarios no se borran: se desactivan y pierden el acceso al instante."
        acciones={
          <Button onClick={() => setAlta(true)}>
            <UserPlus />
            Nuevo usuario
          </Button>
        }
      />

      <Card className="overflow-hidden">
        <Table>
          <TableHeader>
            <TableRow className="hover:bg-transparent">
              <TableHead className="pl-5">Usuario</TableHead>
              <TableHead>Rol</TableHead>
              <TableHead>Estado</TableHead>
              <TableHead className="pr-5 text-right">
                <span className="sr-only">Acciones</span>
              </TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {usuarios.map((u) => (
              <TableRow key={u.usuario} className={cn(!u.activo && "text-muted-foreground")}>
                <TableCell className="pl-5">
                  <div className={cn("flex items-center gap-3", !u.activo && "opacity-60 grayscale")}>
                    <Avatar nombre={u.nombre} clave={u.usuario} />
                    <div>
                      <p className="font-medium">{u.nombre}</p>
                      <p className="text-xs text-muted-foreground">@{u.usuario}</p>
                    </div>
                  </div>
                </TableCell>
                <TableCell>
                  <Badge variant="secondary">{ETIQUETA_ROL[u.rol]}</Badge>
                </TableCell>
                <TableCell>
                  {u.activo ? (
                    <Badge variant="outline" className="border-emerald-200 dark:border-emerald-900 bg-emerald-50 dark:bg-emerald-950/40 text-emerald-700 dark:text-emerald-300">
                      Activo
                    </Badge>
                  ) : (
                    <Badge variant="outline">Desactivado</Badge>
                  )}
                </TableCell>
                <TableCell className="pr-5 text-right">
                  {u.activo && (
                    <Button variant="ghost" size="sm" onClick={() => setADesactivar(u)}>
                      Desactivar
                      {u.usuario === sesion?.usuario && <span className="sr-only"> (tu usuario)</span>}
                    </Button>
                  )}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </Card>

      <DialogoAlta abierto={alta} alCerrar={() => setAlta(false)} />
      <DialogoDesactivar usuario={aDesactivar} alCerrar={() => setADesactivar(null)} />
    </>
  );
}

function DialogoAlta({ abierto, alCerrar }: { abierto: boolean; alCerrar: () => void }) {
  const { crearUsuario, avisar } = useMesa();
  const [usuario, setUsuario] = useState("");
  const [nombre, setNombre] = useState("");
  const [contrasena, setContrasena] = useState("");
  const [rol, setRol] = useState<Rol>("soporte");
  const [error, setError] = useState<string | null>(null);

  function reiniciar() {
    setUsuario("");
    setNombre("");
    setContrasena("");
    setRol("soporte");
    setError(null);
  }

  function enviar(evento: FormEvent) {
    evento.preventDefault();
    const fallo = crearUsuario({ usuario, nombre, contrasena, rol });
    setError(fallo);
    if (!fallo) {
      avisar(`¡@${usuario.trim()} ya es parte del equipo! Puede entrar con su contraseña inicial.`);
      reiniciar();
      alCerrar();
    }
  }

  return (
    <Dialog
      open={abierto}
      onOpenChange={(valor) => {
        if (!valor) {
          reiniciar();
          alCerrar();
        }
      }}
    >
      <DialogContent>
        <form onSubmit={enviar} noValidate className="grid gap-4">
          <DialogHeader>
            <DialogTitle>Nuevo usuario</DialogTitle>
            <DialogDescription>La persona va a poder iniciar sesión con estos datos.</DialogDescription>
          </DialogHeader>
          {error && (
            <Alert variant="destructive">
              <AlertTriangle />
              <AlertDescription>{error}</AlertDescription>
            </Alert>
          )}
          <div className="grid gap-4 sm:grid-cols-2">
            <div className="space-y-2">
              <Label htmlFor="nuevo-usuario">Usuario</Label>
              <Input id="nuevo-usuario" placeholder="por ejemplo: juan.perez" value={usuario} onChange={(e) => setUsuario(e.target.value)} />
              <p className="text-xs text-muted-foreground">Minúsculas, números, punto o guion. De 3 a 50.</p>
            </div>
            <div className="space-y-2">
              <Label htmlFor="nuevo-nombre">Nombre para mostrar</Label>
              <Input id="nuevo-nombre" value={nombre} onChange={(e) => setNombre(e.target.value)} />
            </div>
          </div>
          <div className="space-y-2">
            <Label htmlFor="nueva-contrasena">Contraseña inicial</Label>
            <Input
              id="nueva-contrasena"
              type="password"
              autoComplete="new-password"
              value={contrasena}
              onChange={(e) => setContrasena(e.target.value)}
            />
            <p className={cn("text-xs", contrasena && contrasena.length < 12 ? "text-destructive" : "text-muted-foreground")}>
              Al menos 12 caracteres ({contrasena.length}/12).
            </p>
          </div>
          <div className="space-y-2">
            <Label htmlFor="nuevo-rol">Rol</Label>
            <Select value={rol} onValueChange={(v) => setRol(v as Rol)}>
              <SelectTrigger id="nuevo-rol">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="soporte">Soporte · opera tickets y consulta plazos</SelectItem>
                <SelectItem value="operaciones">Operaciones · además, plazos, usuarios y reportes</SelectItem>
              </SelectContent>
            </Select>
          </div>
          <DialogFooter>
            <Button type="button" variant="ghost" onClick={alCerrar}>
              Cancelar
            </Button>
            <Button type="submit" disabled={!usuario || !contrasena}>
              Crear usuario
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}

function DialogoDesactivar({ usuario, alCerrar }: { usuario: Usuario | null; alCerrar: () => void }) {
  const { desactivarUsuario, avisar } = useMesa();
  const [error, setError] = useState<string | null>(null);

  function confirmar() {
    if (!usuario) return;
    const fallo = desactivarUsuario(usuario.usuario);
    setError(fallo);
    if (!fallo) {
      avisar(`Usuario @${usuario.usuario} desactivado.`);
      alCerrar();
    }
  }

  return (
    <Dialog
      open={usuario !== null}
      onOpenChange={(valor) => {
        if (!valor) {
          setError(null);
          alCerrar();
        }
      }}
    >
      <DialogContent>
        <DialogHeader>
          <DialogTitle>¿Desactivar a {usuario?.nombre}?</DialogTitle>
          <DialogDescription>
            Pierde el acceso al instante, incluidas las sesiones abiertas. El usuario no se borra y su historial se conserva.
          </DialogDescription>
        </DialogHeader>
        {error && (
          <Alert variant="destructive">
            <AlertTriangle />
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}
        <DialogFooter>
          <Button variant="ghost" onClick={alCerrar}>
            Cancelar
          </Button>
          <Button variant="destructive" onClick={confirmar}>
            Desactivar
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
