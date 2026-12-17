// Estado del prototipo en memoria, con las mismas reglas que la API real (MDA-1 a MDA-7).
// Cada acción devuelve un mensaje de error, o null si salió bien.
import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState, type ReactNode } from "react";

import {
  CONTRASENA_DEMO,
  MOTIVO_SLA_VENCIDO,
  MOTIVOS_CIERRE,
  NIVEL_MAXIMO,
  PLAZOS_POR_DEFECTO,
  RESPONSABLES,
  TICKETS_INICIALES,
  USUARIOS_INICIALES,
  ahora,
  escaloAutomaticamente,
  estaVencido,
  estado,
  nivel,
  sumarHoras,
  type Prioridad,
  type Rol,
  type Ticket,
  type Usuario,
} from "./datos";

export interface NuevoTicket {
  titulo: string;
  descripcion: string;
  solicitante: string;
  prioridad: Prioridad;
}

export interface NuevoUsuario {
  usuario: string;
  nombre: string;
  contrasena: string;
  rol: Rol;
}

export interface Aviso {
  mensaje: string;
  tono: "exito" | "alerta";
}

interface Mesa {
  sesion: Usuario | null;
  usuarios: Usuario[];
  tickets: Ticket[];
  plazos: Record<Prioridad, number>;
  responsables: string[];
  motivosCierre: string[];
  aviso: Aviso | null;
  avisar: (mensaje: string, tono?: Aviso["tono"]) => void;
  iniciarSesion: (usuario: string, contrasena: string) => string | null;
  cerrarSesion: () => void;
  crearTicket: (datos: NuevoTicket) => Ticket;
  asignar: (id: string, responsable: string) => string | null;
  responder: (id: string, contenido: string) => string | null;
  editarRespuesta: (id: string, contenido: string) => string | null;
  cambiarPrioridad: (id: string, prioridad: Prioridad) => string | null;
  escalar: (id: string, nivelNuevo: number, motivo: string) => string | null;
  cerrar: (id: string, motivo: string, comentario: string) => string | null;
  modificarPlazos: (plazos: Record<Prioridad, number>) => string | null;
  crearUsuario: (datos: NuevoUsuario) => string | null;
  desactivarUsuario: (usuario: string) => string | null;
}

const ContextoMesa = createContext<Mesa | null>(null);

export function useMesa(): Mesa {
  const mesa = useContext(ContextoMesa);
  if (!mesa) throw new Error("useMesa se usa dentro de <ProveedorMesa>");
  return mesa;
}

const FORMATO_USUARIO = /^[a-z0-9._-]{3,50}$/;

export function ProveedorMesa({ children }: { children: ReactNode }) {
  const [sesion, setSesion] = useState<Usuario | null>(null);
  const [usuarios, setUsuarios] = useState<Usuario[]>(USUARIOS_INICIALES);
  const [tickets, setTickets] = useState<Ticket[]>(TICKETS_INICIALES);
  const [plazos, setPlazos] = useState<Record<Prioridad, number>>(PLAZOS_POR_DEFECTO);
  const [aviso, setAviso] = useState<Aviso | null>(null);
  const temporizador = useRef<number | undefined>(undefined);

  const avisar = useCallback((mensaje: string, tono: Aviso["tono"] = "exito") => {
    setAviso({ mensaje, tono });
    window.clearTimeout(temporizador.current);
    // Las alertas quedan más tiempo: hay que llegar a leerlas.
    temporizador.current = window.setTimeout(() => setAviso(null), tono === "alerta" ? 7000 : 3500);
  }, []);

  const buscar = (id: string) => tickets.find((t) => t.id === id);
  const actualizar = (id: string, cambio: (t: Ticket) => Ticket) =>
    setTickets((actuales) => actuales.map((t) => (t.id === id ? cambio(t) : t)));

  // MDA-6: el revisor escala solo los vencidos sin respuesta, una vez. En el prototipo revisa cada 30 segundos.
  useEffect(() => {
    const revisar = () =>
      setTickets((actuales) =>
        actuales.map((t) => {
          const momento = ahora();
          if (!estaVencido(t, momento) || t.respuesta || nivel(t) >= NIVEL_MAXIMO || escaloAutomaticamente(t)) return t;
          return {
            ...t,
            escalamientos: [
              ...t.escalamientos,
              { nivelAnterior: nivel(t), nivelNuevo: nivel(t) + 1, motivo: MOTIVO_SLA_VENCIDO, escaladoEn: momento.toISOString(), usuario: null },
            ],
          };
        }),
      );
    revisar();
    const intervalo = window.setInterval(revisar, 30_000);
    return () => window.clearInterval(intervalo);
  }, []);

  // Si el revisor escala un ticket mientras alguien está trabajando, se le avisa.
  const escaladosAntes = useRef<Set<string> | null>(null);
  useEffect(() => {
    const escalados = new Set(tickets.filter(escaloAutomaticamente).map((t) => t.id));
    const antes = escaladosAntes.current;
    escaladosAntes.current = escalados;
    if (!antes || !sesion) return;
    const nuevos = tickets.filter((t) => escalados.has(t.id) && !antes.has(t.id));
    if (nuevos.length === 1) {
      avisar(`El ticket #${nuevos[0].numero} venció sin respuesta y el sistema lo escaló a nivel ${nivel(nuevos[0])}.`, "alerta");
    } else if (nuevos.length > 1) {
      avisar(`${nuevos.length} tickets vencieron sin respuesta y el sistema los escaló un nivel.`, "alerta");
    }
  }, [tickets, sesion, avisar]);

  const valor: Mesa = {
    sesion,
    usuarios,
    tickets,
    plazos,
    responsables: RESPONSABLES,
    motivosCierre: MOTIVOS_CIERRE,
    aviso,
    avisar,

    // MDA-4b: el mensaje no dice qué dato falló.
    iniciarSesion(usuario, contrasena) {
      const encontrado = usuarios.find((u) => u.usuario === usuario.trim().toLowerCase());
      if (!encontrado || !encontrado.activo || contrasena !== CONTRASENA_DEMO) return "Usuario o contraseña incorrectos.";
      setSesion(encontrado);
      return null;
    },

    cerrarSesion() {
      setSesion(null);
    },

    crearTicket(datos) {
      const creadoEn = ahora().toISOString();
      const numero = Math.max(...tickets.map((t) => t.numero)) + 1;
      const ticket: Ticket = {
        id: `t-${numero}`,
        numero,
        titulo: datos.titulo.trim(),
        descripcion: datos.descripcion.trim() || undefined,
        solicitante: datos.solicitante.trim() || "Sin indicar",
        prioridad: datos.prioridad,
        creadoEn,
        venceEn: sumarHoras(creadoEn, plazos[datos.prioridad]),
        asignaciones: [],
        escalamientos: [],
      };
      setTickets((actuales) => [...actuales, ticket]);
      return ticket;
    },

    // MDA-2: se reasigna solo mientras no haya respuesta.
    asignar(id, responsable) {
      const t = buscar(id);
      if (!t) return "El ticket no existe.";
      if (t.respuesta) return "El ticket ya tiene respuesta: no se puede reasignar.";
      actualizar(id, (x) => ({ ...x, asignaciones: [...x.asignaciones, { responsable, asignadoEn: ahora().toISOString() }] }));
      return null;
    },

    // MDA-2: primero se asigna y después se responde, una sola vez.
    responder(id, contenido) {
      const t = buscar(id);
      if (!t) return "El ticket no existe.";
      if (!contenido.trim()) return "La respuesta no puede estar vacía.";
      if (t.asignaciones.length === 0) return "Primero hay que asignar un responsable.";
      if (t.respuesta) return "El ticket ya tiene respuesta.";
      actualizar(id, (x) => ({ ...x, respuesta: { contenido: contenido.trim(), respondidoEn: ahora().toISOString() } }));
      return null;
    },

    // MDA-2 y MDA-3: se edita hasta que el ticket se cierra; queda la hora de la última edición.
    editarRespuesta(id, contenido) {
      const t = buscar(id);
      if (!t?.respuesta) return "El ticket no tiene respuesta.";
      if (!contenido.trim()) return "La respuesta no puede estar vacía.";
      if (estado(t) === "cerrado") return "El ticket está cerrado: no se puede editar la respuesta.";
      actualizar(id, (x) => ({
        ...x,
        respuesta: { ...x.respuesta!, contenido: contenido.trim(), editadoEn: ahora().toISOString() },
      }));
      return null;
    },

    // MDA-4: se cambia sin respuesta; el vencimiento se recalcula desde la creación.
    cambiarPrioridad(id, prioridad) {
      const t = buscar(id);
      if (!t) return "El ticket no existe.";
      if (t.respuesta) return "El ticket ya tiene respuesta: no se puede cambiar la prioridad.";
      actualizar(id, (x) => ({ ...x, prioridad, venceEn: sumarHoras(x.creadoEn, plazos[prioridad]) }));
      return null;
    },

    // MDA-5: de a un nivel, con motivo, mientras no haya respuesta.
    escalar(id, nivelNuevo, motivo) {
      const t = buscar(id);
      if (!t) return "El ticket no existe.";
      if (!motivo.trim()) return "Indicá el motivo del cambio de nivel.";
      if (t.respuesta) return "El ticket ya tiene respuesta: no se puede cambiar el nivel.";
      if (Math.abs(nivelNuevo - nivel(t)) !== 1 || nivelNuevo < 1 || nivelNuevo > NIVEL_MAXIMO)
        return "Solo se puede pasar al nivel inmediato superior o inferior.";
      actualizar(id, (x) => ({
        ...x,
        escalamientos: [
          ...x.escalamientos,
          { nivelAnterior: nivel(x), nivelNuevo, motivo: motivo.trim(), escaladoEn: ahora().toISOString(), usuario: sesion?.usuario ?? null },
        ],
      }));
      return null;
    },

    // MDA-3: solo un ticket respondido, con un motivo de la lista. No se reabre.
    cerrar(id, motivo, comentario) {
      const t = buscar(id);
      if (!t) return "El ticket no existe.";
      if (!MOTIVOS_CIERRE.includes(motivo)) return "Elegí un motivo de cierre.";
      if (estado(t) === "cerrado") return "El ticket ya está cerrado.";
      if (!t.respuesta) return "El ticket no tiene respuesta: no se puede cerrar.";
      if (comentario.length > 2000) return "El comentario admite hasta 2000 caracteres.";
      actualizar(id, (x) => ({
        ...x,
        cierre: { motivo, comentario: comentario.trim() || undefined, cerradoEn: ahora().toISOString() },
      }));
      return null;
    },

    // MDA-4: enteros mayores que cero. Los vencimientos ya calculados no cambian.
    modificarPlazos(nuevos) {
      if (sesion?.rol !== "operaciones") return "Tu rol no permite esta operación.";
      if (Object.values(nuevos).some((h) => !Number.isInteger(h) || h <= 0))
        return "Cada plazo tiene que ser un número entero de horas mayor que cero.";
      setPlazos(nuevos);
      return null;
    },

    // MDA-4b: nombre único y con formato; contraseña de al menos 12 caracteres.
    crearUsuario(datos) {
      if (sesion?.rol !== "operaciones") return "Tu rol no permite esta operación.";
      const usuario = datos.usuario.trim();
      if (!FORMATO_USUARIO.test(usuario))
        return "El usuario debe tener de 3 a 50 caracteres: minúsculas, números, punto, guion o guion bajo.";
      if (datos.contrasena.length < 12) return "La contraseña debe tener al menos 12 caracteres.";
      if (usuarios.some((u) => u.usuario === usuario)) return "Ya existe un usuario con ese nombre.";
      setUsuarios((actuales) => [
        ...actuales,
        { usuario, nombre: datos.nombre.trim() || usuario, rol: datos.rol, activo: true },
      ]);
      return null;
    },

    // MDA-4b: se desactiva, no se borra; nunca queda el sistema sin operaciones activo.
    desactivarUsuario(usuario) {
      if (sesion?.rol !== "operaciones") return "Tu rol no permite esta operación.";
      const u = usuarios.find((x) => x.usuario === usuario);
      if (!u) return "El usuario no existe.";
      if (!u.activo) return "El usuario ya está desactivado.";
      const operacionesActivos = usuarios.filter((x) => x.rol === "operaciones" && x.activo).length;
      if (u.rol === "operaciones" && operacionesActivos <= 1)
        return "Es el último usuario de operaciones activo: no se puede desactivar.";
      setUsuarios((actuales) => actuales.map((x) => (x.usuario === usuario ? { ...x, activo: false } : x)));
      return null;
    },
  };

  const memo = useMemo(() => valor, [sesion, usuarios, tickets, plazos, aviso]); // eslint-disable-line react-hooks/exhaustive-deps
  return <ContextoMesa.Provider value={memo}>{children}</ContextoMesa.Provider>;
}
