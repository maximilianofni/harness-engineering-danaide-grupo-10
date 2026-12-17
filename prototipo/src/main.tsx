import { StrictMode } from "react";
import { createRoot } from "react-dom/client";

import App from "./App";
import { ProveedorMesa } from "./lib/mesa";
import "./index.css";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <ProveedorMesa>
      <App />
    </ProveedorMesa>
  </StrictMode>,
);
