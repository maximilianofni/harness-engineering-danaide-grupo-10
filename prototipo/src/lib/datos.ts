// Modelo y reglas del prototipo. Siguen los specs de MDA-1 a MDA-7 de la API real.
// Todos los datos son ficticios.

export type Prioridad = "critica" | "alta" | "media" | "baja";
export type Rol = "soporte" | "operaciones";

export const PRIORIDADES: Prioridad[] = ["critica", "alta", "media", "baja"];

export const ETIQUETA_PRIORIDAD: Record<Prioridad, string> = {
  critica: "Crítica",
  alta: "Alta",
  media: "Media",
  baja: "Baja",
};

export const ETIQUETA_ROL: Record<Rol, string> = {
  soporte: "Soporte",
  operaciones: "Operaciones",
};

// Plazos por defecto del spec de MDA-4, en horas corridas.
export const PLAZOS_POR_DEFECTO: Record<Prioridad, number> = { critica: 4, alta: 8, media: 24, baja: 72 };

// Listas de la configuración (MDA-2 y MDA-3). Nombres ficticios.
export const RESPONSABLES = ["ana", "bruno", "carla"];
export const MOTIVOS_CIERRE = ["resuelto", "duplicado", "no reproducible", "sin respuesta del solicitante", "fuera de alcance"];

export const NIVEL_MAXIMO = 3;
export const MOTIVO_SLA_VENCIDO = "SLA vencido";
export const CONTRASENA_DEMO = "contrasena-demo";

export interface Usuario {
  usuario: string;
  nombre: string;
  rol: Rol;
  activo: boolean;
}

export interface Asignacion {
  responsable: string;
  asignadoEn: string;
}

export interface Respuesta {
  contenido: string;
  respondidoEn: string;
  editadoEn?: string;
}

export interface Cierre {
  motivo: string;
  comentario?: string;
  cerradoEn: string;
}

export interface Escalamiento {
  nivelAnterior: number;
  nivelNuevo: number;
  motivo: string;
  escaladoEn: string;
  // Sin usuario: escalamiento automático por SLA vencido (MDA-6).
  usuario: string | null;
}

export interface Ticket {
  id: string;
  numero: number;
  titulo: string;
  descripcion?: string;
  solicitante: string;
  prioridad: Prioridad;
  creadoEn: string;
  venceEn: string;
  asignaciones: Asignacion[];
  respuesta?: Respuesta;
  cierre?: Cierre;
  escalamientos: Escalamiento[];
}

// ---------------------------------------------------------------------------
// Reloj del prototipo: arranca en una fecha fija y avanza con el tiempo real.
// ---------------------------------------------------------------------------

const AHORA_BASE = Date.parse("2026-12-17T14:00:00Z");
const INICIO_REAL = Date.now();

export function ahora(): Date {
  return new Date(AHORA_BASE + (Date.now() - INICIO_REAL));
}

function haceHoras(horas: number): string {
  return new Date(AHORA_BASE - horas * 3_600_000).toISOString();
}

export function sumarHoras(iso: string, horas: number): string {
  return new Date(Date.parse(iso) + horas * 3_600_000).toISOString();
}

// ---------------------------------------------------------------------------
// Datos derivados, como en la API: no se guardan, se calculan.
// ---------------------------------------------------------------------------

export function responsableActual(ticket: Ticket): string | undefined {
  return ticket.asignaciones.at(-1)?.responsable;
}

export function estado(ticket: Ticket): "abierto" | "cerrado" {
  return ticket.cierre ? "cerrado" : "abierto";
}

export function nivel(ticket: Ticket): number {
  return ticket.escalamientos.at(-1)?.nivelNuevo ?? 1;
}

// MDA-6: vencido si pasó el vencimiento sin respuesta, o si se respondió tarde.
export function estaVencido(ticket: Ticket, momento: Date = ahora()): boolean {
  const vence = Date.parse(ticket.venceEn);
  if (ticket.respuesta) return Date.parse(ticket.respuesta.respondidoEn) > vence;
  return momento.getTime() > vence;
}

export function escaloAutomaticamente(ticket: Ticket): boolean {
  return ticket.escalamientos.some((e) => e.usuario === null);
}

// MDA-6: primero los vencidos sin respuesta, del más atrasado; después el resto, en orden de creación.
export function ordenarParaListado(tickets: Ticket[], momento: Date = ahora()): Ticket[] {
  const urgente = (t: Ticket) => estaVencido(t, momento) && !t.respuesta;
  return [...tickets].sort((a, b) => {
    const ua = urgente(a);
    const ub = urgente(b);
    if (ua && ub) return Date.parse(a.venceEn) - Date.parse(b.venceEn) || a.numero - b.numero;
    if (ua) return -1;
    if (ub) return 1;
    return a.numero - b.numero;
  });
}

// ---------------------------------------------------------------------------
// Formatos para mostrar.
// ---------------------------------------------------------------------------

const formatoFecha = new Intl.DateTimeFormat("es-AR", {
  day: "2-digit",
  month: "2-digit",
  hour: "2-digit",
  minute: "2-digit",
});

export function fechaCorta(iso: string): string {
  return formatoFecha.format(new Date(iso));
}

export function duracion(milisegundos: number): string {
  const minutos = Math.round(Math.abs(milisegundos) / 60_000);
  if (minutos < 60) return `${minutos} min`;
  const horas = Math.floor(minutos / 60);
  if (horas < 48) {
    const resto = minutos % 60;
    return resto ? `${horas} h ${resto} min` : `${horas} h`;
  }
  return `${Math.round(horas / 24)} días`;
}

export function textoVencimiento(ticket: Ticket, momento: Date = ahora()): string {
  const diferencia = Date.parse(ticket.venceEn) - momento.getTime();
  if (ticket.respuesta) {
    return estaVencido(ticket, momento) ? "Respondido fuera de plazo" : "Respondido a tiempo";
  }
  return diferencia >= 0 ? `Vence en ${duracion(diferencia)}` : `Vencido hace ${duracion(diferencia)}`;
}

// ---------------------------------------------------------------------------
// Datos iniciales ficticios.
// ---------------------------------------------------------------------------

export const USUARIOS_INICIALES: Usuario[] = [
  { usuario: "sofia", nombre: "Sofía", rol: "operaciones", activo: true },
  { usuario: "martin", nombre: "Martín", rol: "soporte", activo: true },
  { usuario: "lucia", nombre: "Lucía", rol: "soporte", activo: true },
  { usuario: "tomas", nombre: "Tomás", rol: "soporte", activo: false },
];

interface Semilla {
  numero: number;
  titulo: string;
  descripcion: string;
  solicitante: string;
  prioridad: Prioridad;
  creadoHace: number;
  asignaciones?: [string, number][];
  respuesta?: [string, number];
  cierre?: [string, number, string?];
  escalamientos?: [number, number, string, number, string | null][];
}

const SEMILLAS: Semilla[] = [
  {
    numero: 1041,
    titulo: "Solicitud de licencia de diseño",
    descripcion: "Necesito una licencia del programa de diseño para el equipo de marketing.",
    solicitante: "Marketing",
    prioridad: "baja",
    creadoHace: 50,
    asignaciones: [["bruno", 49.5]],
    respuesta: ["Las licencias de software se piden por el circuito de compras. Te paso el formulario.", 49],
    cierre: ["fuera de alcance", 48, "Derivado a compras."],
  },
  {
    numero: 1042,
    titulo: "No llegan los correos de un proveedor",
    descripcion: "Desde ayer no recibimos correos del dominio de un proveedor.",
    solicitante: "Compras",
    prioridad: "media",
    creadoHace: 40,
    asignaciones: [["carla", 39.8]],
    respuesta: ["Es el mismo caso que otro ticket abierto de Compras. Lo seguimos ahí.", 39],
    cierre: ["duplicado", 38.5],
  },
  {
    numero: 1043,
    titulo: "Error al exportar el reporte mensual",
    descripcion: "Al exportar el reporte mensual a planilla aparece un error y no se descarga el archivo.",
    solicitante: "Finanzas",
    prioridad: "alta",
    creadoHace: 30,
    asignaciones: [["ana", 29]],
    respuesta: ["Se corrigió el formato de fecha que rompía la exportación. Ya se puede descargar.", 20],
    cierre: ["resuelto", 19, "Verificado con el solicitante."],
  },
  {
    numero: 1044,
    titulo: "Lentitud en el sistema de ventas",
    descripcion: "El sistema de ventas tarda más de un minuto en abrir cada pedido.",
    solicitante: "Ventas",
    prioridad: "media",
    creadoHace: 26,
    asignaciones: [["bruno", 25]],
    escalamientos: [[1, 2, MOTIVO_SLA_VENCIDO, 1.5, null]],
  },
  {
    numero: 1045,
    titulo: "Alta de usuario en el sistema contable",
    descripcion: "Ingresa una persona nueva al área contable el lunes y necesita usuario.",
    solicitante: "Recursos Humanos",
    prioridad: "baja",
    creadoHace: 20,
    asignaciones: [["carla", 19]],
    respuesta: ["Usuario creado. Las credenciales se entregan en mano el lunes.", 18],
  },
  {
    numero: 1046,
    titulo: "La VPN se desconecta cada 10 minutos",
    descripcion: "Trabajando desde casa, la VPN se corta cada 10 minutos y hay que volver a conectarse.",
    solicitante: "Legales",
    prioridad: "alta",
    creadoHace: 10,
    asignaciones: [["bruno", 9.5]],
    escalamientos: [
      [1, 2, "Requiere revisar la configuración del firewall", 9, "martin"],
      [2, 3, MOTIVO_SLA_VENCIDO, 1.8, null],
    ],
  },
  {
    numero: 1047,
    titulo: "No puedo acceder al correo",
    descripcion: "Desde esta mañana el correo me pide la contraseña una y otra vez y no me deja entrar.",
    solicitante: "Dirección",
    prioridad: "critica",
    creadoHace: 6,
    escalamientos: [[1, 2, MOTIVO_SLA_VENCIDO, 1.9, null]],
  },
  {
    numero: 1048,
    titulo: "Impresora del tercer piso sin conexión",
    descripcion: "La impresora del tercer piso no aparece en la red.",
    solicitante: "Administración",
    prioridad: "media",
    creadoHace: 3,
    asignaciones: [["ana", 2.5]],
  },
  {
    numero: 1049,
    titulo: "Cambio de contraseña bloqueado",
    descripcion: "El sistema no me deja cambiar la contraseña: dice que no cumple los requisitos.",
    solicitante: "Logística",
    prioridad: "alta",
    creadoHace: 2,
    asignaciones: [["carla", 1.5]],
  },
  {
    numero: 1050,
    titulo: "Pantalla azul al iniciar la computadora",
    descripcion: "La computadora de recepción muestra una pantalla azul al encender.",
    solicitante: "Recepción",
    prioridad: "critica",
    creadoHace: 1,
  },
];

function crearDesdeSemilla(s: Semilla): Ticket {
  const creadoEn = haceHoras(s.creadoHace);
  return {
    id: `t-${s.numero}`,
    numero: s.numero,
    titulo: s.titulo,
    descripcion: s.descripcion,
    solicitante: s.solicitante,
    prioridad: s.prioridad,
    creadoEn,
    venceEn: sumarHoras(creadoEn, PLAZOS_POR_DEFECTO[s.prioridad]),
    asignaciones: (s.asignaciones ?? []).map(([responsable, hace]) => ({ responsable, asignadoEn: haceHoras(hace) })),
    respuesta: s.respuesta ? { contenido: s.respuesta[0], respondidoEn: haceHoras(s.respuesta[1]) } : undefined,
    cierre: s.cierre ? { motivo: s.cierre[0], cerradoEn: haceHoras(s.cierre[1]), comentario: s.cierre[2] } : undefined,
    escalamientos: (s.escalamientos ?? []).map(([nivelAnterior, nivelNuevo, motivo, hace, usuario]) => ({
      nivelAnterior,
      nivelNuevo,
      motivo,
      escaladoEn: haceHoras(hace),
      usuario,
    })),
  };
}

export const TICKETS_INICIALES: Ticket[] = SEMILLAS.map(crearDesdeSemilla);
