# Checklist de harness seguro (mi propuesta para el grupo)

Es la plantilla de `docs/checklist-harness-seguro.md` de la rama `gates`, completada con lo que hay hoy en el repo. **La del grupo sigue vacía.** Esta es mi propuesta para que la completen juntos.

- **Capa:** regla (instrucción escrita), hook (en la máquina de quien trabaja), gate (en CI) o persona.
- **Ojo:** los hooks y gates están en la rama `gates` (PR #1), que todavía no tiene merge. Hasta entonces no actúan sobre `main`.

| Control | Cómo lo resolvemos | Dónde está | Capa | Pendiente (quién) |
|---|---|---|---|---|
| Contexto que ve el agente | El agente no indexa ni lee `.env`, claves, certificados, `secrets/` ni credenciales de herramientas | `.cursorignore` y `.cursor/hooks/contexto.py` (beforeReadFile, falla cerrado), en la rama `gates` | Hook | Integrar el PR #1 (el grupo) |
| Secretos fuera del repo | `.env` no se versiona; gitleaks revisa toda la historia de la rama en cada PR | `.gitignore` y el job "Secretos (gitleaks)" de `.github/workflows/gates.yml` | Gate | Integrar el PR #1 y marcar el check como obligatorio en el fork (quien administra el fork) |
| Datos personales y redacción | Solo datos sintéticos: nombres, clientes y tickets inventados | Solo en `constitution.md` §4 | **Regla (instrucción)** | Reforzarlo con el hook "datos sintéticos" de [hook-propio.md](hook-propio.md) (Cami lo propone; el grupo aprueba) |
| Aislamiento de repositorio y entorno | Un fork por grupo; cada persona trabaja en su rama | Fork `maximilianofni/harness-engineering-danaide-grupo-10` | Configuración del fork | Definir dónde corre el agente (sandbox o máquina propia) (el grupo) |
| Niveles de permiso del agente | Tres carriles en la terminal: nunca (push a main, forzado, `rm -rf`, `.env`), con OK (otro push) y solo (el resto) | `.cursor/hooks/comandos.py` (beforeShellExecution, falla cerrado), en `gates` | Hook | Revisar los permisos efectivos de los MCP que use cada persona, por ejemplo Figma (cada persona) |
| Revisión humana antes del merge | Todo cambio entra por PR revisado por otra persona | `constitution.md` §2 y §5 | **Regla, hoy no se cumple** | MDA-1 entró a `main` sin PR. Activar la protección de `main` para exigir revisión (quien administra el fork) |
| Hooks y gates en CI | Tres hooks locales y cuatro gates (trazabilidad, eval, gitleaks, tests y lint) | `.cursor/hooks.json` y `.github/workflows/gates.yml`, en `gates` | Hook y gate | Merge del PR #1 y checks obligatorios (el grupo) |
| Eval de la calidad del trabajo del agente | Rúbrica determinista sobre cada spec, umbral 70 | `evals/eval_spec.py`, en `gates` | Gate | Decidir si el umbral sigue en 70 y si la eval también mira `camila/historias/` (el grupo) |

## Lo que muestra el checklist

- **Dos controles viven solo en una instrucción:** datos personales y revisión humana. Los dos están escritos en la constitución, y ninguno tiene un archivo, un hook ni un gate que lo haga cumplir.
- **La revisión humana es la más urgente:** ya se incumplió con MDA-1, que entró a `main` con commits directos.
