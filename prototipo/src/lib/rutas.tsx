// Navegación por el hash de la URL (#/tickets/t-1047). No depende de la ruta donde se publique.
import { forwardRef, useEffect, useState, type AnchorHTMLAttributes } from "react";

export function rutaActual(): string {
  const hash = window.location.hash.replace(/^#/, "");
  return hash || "/tickets";
}

export function useRuta(): string {
  const [ruta, setRuta] = useState(rutaActual());
  useEffect(() => {
    const alCambiar = () => {
      setRuta(rutaActual());
      window.scrollTo({ top: 0 });
    };
    window.addEventListener("hashchange", alCambiar);
    return () => window.removeEventListener("hashchange", alCambiar);
  }, []);
  return ruta;
}

export function navegar(ruta: string): void {
  window.location.hash = ruta;
}

// Con forwardRef, para poder usarlo dentro de <Button asChild> de shadcn/ui.
export const Enlace = forwardRef<HTMLAnchorElement, { a: string } & AnchorHTMLAttributes<HTMLAnchorElement>>(
  ({ a, ...props }, ref) => <a ref={ref} href={`#${a}`} {...props} />,
);
Enlace.displayName = "Enlace";
