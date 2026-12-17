import { Marco } from "./components/marco";
import { useMesa } from "./lib/mesa";
import { useRuta } from "./lib/rutas";
import { DetalleTicket } from "./pantallas/DetalleTicket";
import { InicioSesion } from "./pantallas/InicioSesion";
import { NuevoTicket } from "./pantallas/NuevoTicket";
import { Plazos } from "./pantallas/Plazos";
import { Reportes } from "./pantallas/Reportes";
import { SinPermiso } from "./pantallas/SinPermiso";
import { Tickets } from "./pantallas/Tickets";
import { Usuarios } from "./pantallas/Usuarios";

export default function App() {
  const { sesion } = useMesa();
  const ruta = useRuta();

  if (!sesion) return <InicioSesion />;
  const esOperaciones = sesion.rol === "operaciones";

  let pantalla;
  if (ruta === "/tickets/nuevo") pantalla = <NuevoTicket />;
  else if (ruta.startsWith("/tickets/")) pantalla = <DetalleTicket id={decodeURIComponent(ruta.slice("/tickets/".length))} />;
  else if (ruta === "/plazos") pantalla = <Plazos />;
  else if (ruta === "/usuarios") pantalla = esOperaciones ? <Usuarios /> : <SinPermiso />;
  else if (ruta === "/reportes") pantalla = esOperaciones ? <Reportes /> : <SinPermiso />;
  else pantalla = <Tickets />;

  return <Marco ruta={ruta}>{pantalla}</Marco>;
}
